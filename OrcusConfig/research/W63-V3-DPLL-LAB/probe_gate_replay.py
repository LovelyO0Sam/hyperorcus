# Independent native-Thumb lab. No physical input or optical measurement.
from sof_preempt_guard import *
from unicorn import UC_HOOK_MEM_READ
def stages(mode,passive):
 seq=[(46,48,2),(50,52,2),(91,92,1),(96,104,8),(106,0,0)]
 if mode>=13:seq[2:2]=[(56,58,0 if passive and mode<15 else 2),(74,0,0),(84,0,0)]
 return seq

def good(c,runner,mode,passive):
 b,im,fn,_=c
 with Arm(im,layout=S.LAYOUT) as m:
  if mode>=11:m.uc.mem_map(0x5f938000,4096)
  st,sensor=runner(m,im,fn,mode);out=[];count=[0]
  m.uc.hook_add(UC_HOOK_CODE,lambda u,a,n,x:count.__setitem__(0,count[0]+1))
  for i,bits in enumerate([4]*8+[6]*2+[7]*8+[6]*2+[0,5,7,6],1):
   ref(m,st,fn,1 if mode%2 else 3,i);n0=len(st['starts']);samples=len(st['samples']);trace=[]
   for t,e,n in stages(mode,passive):
    if mode>=11:m.put32(0x5f93800c,{56:bits>>2,74:(bits>>1)&1,84:bits&1,91:0,106:1}.get(t,0)<<8)
    assert m.u32(TIMER+0x544)==t
    start_count=count[0];trigger(m,fn['irq'],st,t)
    if t==56 and fn.get('conditional_track') and mode>=15 and m.byte(FLAG+91)==25:n=0
    if n:complete(m,st,e,n)
    trace.append((t,count[0]-start_count))
   assert not m.byte(FLAG+16) and len(st['samples'])==samples+1
   seq=st['starts'][n0:]
   if mode<13 or (passive and (mode<15 or seq[1]=='c040')):assert seq==['c041','c040','16','ff'*8],seq
   else:assert seq[0]=='c041' and seq[1] in ('c218','c219','c21a') and seq[2:]==['c040','16','ff'*8],seq
   out.append((seq,bytes(m.uc.mem_read(FLAG,96)),st['samples'][-1],trace))
   st['now']=0;m.put32(TIMER+0x140,1);m.run(fn['irq']);m.put32(TIMER+0x140,0)
  stop(m,fn,sensor);return out
def failure(c,mode,mask,t,kind):
 b,im,fn,_=c
 with Arm(im,layout=S.LAYOUT) as m:
  m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,mode);ref(m,st,fn,1 if mode==13 else 3,1);m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
  seen=[]
  if kind=='gpio_late':
   def late(u,access,a,n,v,x):
    if st['now']==t:st['now']=t+3;seen.append(1)
   m.uc.hook_add(UC_HOOK_MEM_READ,late,begin=0x5f93800c,end=0x5f93800c)
  active=True
  for now,end,n in stages(mode,True):
   if now==t and kind=='start_fail':m.stub(0xe06dc34,value=0)
   trigger(m,fn['irq'],st,now+3 if now==t and kind=='irq_late' else now)
   if m.byte(FLAG+16):break
   if n and not(now==t and kind=='missing'):
    complete(m,st,end,n-1 if now==t and kind=='short' else n)
   if m.byte(FLAG+16):break
  if kind=='gpio_late' and t in (56,74,84,106):
   assert seen==[1] and not m.byte(FLAG+16) and m.byte(FLAG+12)==1 and len(st['samples'])==1 and m.byte(FLAG+88)>7 and m.byte(FLAG+94)==0,(mode,t,seen,m.byte(FLAG+88))
   stop(m,fn,sensor)
  else:
   if m.byte(FLAG+16) and m.byte(FLAG+12) and m.u32(TIMER+0x544):
    count=len(st['starts']);trigger(m,fn['irq'],st,m.u32(TIMER+0x544));assert len(st['starts'])==count
   assert m.byte(FLAG+16) and not m.byte(FLAG+12) and m.u32(TIMER+0x544)==0 and not m.byte(FLAG+94),(mode,t,kind,st['starts'])
   if kind=='missing':complete(m,st,st['now']+1,2)
   finish(m,st,fn,sensor,t,False)
  assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
def check(new):
 p=HERE.parent/'W47-R27';old=load('w47_probe_old',p/'mouse23.py').mouse();oldr=load('w47_probe_replay',p/'replay.py')
 deltas={}
 for mode in (1,2,11,12,13,14,15,16):
  a=good(old,oldr.init,mode,False);z=good(new,init,mode,True)
  assert len(a)==len(z)==24
  deltas[mode]=[]
  for (s1,f1,x1,tr1),(s2,f2,x2,tr2) in zip(a,z):
   if mode>=15:
    i=len(deltas[mode])
    assert x1==x2 and f1[:89]==f2[:89]
    # In this trace W47 emits a second pulse during W63 holdoff.
    if mode==15 and i>=18:
     assert f1[92:]==bytes([1,0,1,0]) and f2[89:]==bytes([0,32+i-9,25,0,0,1,0])
     assert s1[1]==('c218' if i==18 else 'c219') and s1[:1]+s1[2:]==s2
    else:
     assert f1[92:]==f2[92:]
     assert s1==s2 or (s1[1]=='c219' and s1[:1]+s1[2:]==s2)
    deltas[mode].append(sum(n for t,n in tr1)-sum(n for t,n in tr2))
    continue
   assert x1==x2
   if mode==12 and f1!=f2:
    assert f1[91]==25 and f2[91]==0 and f1[:91]==f2[:91] and f1[92:]==f2[92:] and f2[90]>=16
   else:assert f1==f2
   assert s1==s2 if mode not in (13,14) else len(s1)==len(s2)+1
   if mode<13:
    assert [z-a for (_,a),(_,z) in zip(tr1,tr2)]==([6,6,-1,-3,6] if mode<11 else [6,6,-1,-3,4]),(mode,tr1,tr2)
   deltas[mode].append(sum(n for t,n in tr1)-sum(n for t,n in tr2))
 cases=0
 for mode,mask in itertools.product((13,14),(0,1)):
  for t,kind in [(t,k) for t in (46,50) for k in ('start_fail','missing','short','irq_late')]+[(t,'irq_late') for t in (56,74,84,91,96,106)]+[(t,'gpio_late') for t in (56,74,84,91,106)]:
   failure(new,mode,mask,t,kind);cases+=1
 return dict(native_frame_comparisons=192,passive_probe_frames=48,late_fault_recovery_cases=cases,native_instruction_savings={m:[min(d),max(d)] for m,d in deltas.items()},physical_sensor_or_latency_measured=False)
if __name__=='__main__':print(check(mouse()))
