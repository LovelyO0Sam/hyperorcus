from pathlib import Path
import hashlib,sys,json,struct,itertools
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'W134-LAB'))
from test134 import Arm,S,LAB,Image,w,q
from phase_hid_record_init_candidate import reset_queue,SPECS
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_BASEPRI,UC_ARM_REG_PRIMASK
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
PINNED={
 'W112':('W112-LAB/W112-RELEASE.hex','59caff9a5fdefc7620b4578dcc307af2d3485a1ed7728bb0442dfdce431e8d2e'),
 'W131':('W131-LAB/W131-OFFLINE.hex','42302a191bd6f21c95392bf4e329b5c2655195cf1c17134c302ebe325900811f'),
 'W134':('W134-LAB/W134-OFFLINE.hex','345e7f4c8359bb689df257109a282a0c5b4edbb2323d905c3e79ef5aeb606620')}
X,Y=0x2300e04a,0x2300e048
NATIVE_ACCUM=0xe072e4c
IRQ=0xe06dce8
USB_PRODUCE=SPECS['mouse']['entry']
USB_RING=SPECS['mouse']['queue']
def clamp(i):return max(-32768,min(32767,i))
def xy(p):return struct.unpack('<hh',p)
def sh(m,p):return xy(m.uc.mem_read(p,4))
def signed(b):return b if b<128 else b-256
def trial(im,wireless,point,first,second,rate=1,wrap=24,wheel=0,irq_ok=True):
 # This is an offline fixture. Q/producer/consumer, native callback arithmetic,
 # timer IRQ wrapper, interface flags, wired native submit/copy and HID
 # packet queue are real Thumb. Hardware transport is an explicit boundary.
 with Arm(im,layout=S.LAYOUT) as m:
  w.configure(m,int(wireless),0,rate)
  for a in (0xe068c0c,0xe06a0a4,0xe06a0dc,0xe075858,0xe075398,0xe0692dc,0xe06c2c8,0xe06d678):
   m.stub(a,value=0)
  m.stub(0xe06ffc8,value=int(wireless))
  # Ordinary neutral axis scaling/orientation and a due report timer.
  for lit,v in ((0xe072d44,0),(0xe072c3c,rate),(0xe06dd70,rate),(0xe072c38,rate-1)):
   m.uc.mem_write(im.u32(lit),bytes([v]))
  assert im.u32(0xe0676c8)==IRQ|1
  m.put32(0x2300d390,0);m.put32(0x2300d394,0)
  m.put32(0x2300d3ac,0);m.put32(0x2300d2d0,0)
  for p,v in ((0x2300e70d,1),(0x2300e6fd,2),(0x2300e711,0),(0x2300e2ac,0)):
   m.uc.mem_write(p,bytes([v]))
  m.put32(0x2300bb8c,0)
  m.put32(Y,0);m.uc.mem_write(Y-4,b'\x42'*4);m.uc.mem_write(X+2,b'\x81'*2)
  appfifo=[];attempts=[];placed=[]
  inirq=[False];rejectfirst=[first is not None]
  def accepted():
   ok=not rejectfirst[0] and (not inirq[0] or irq_ok)
   rejectfirst[0]=False
   return ok
  def alloc(c):
   assert c.reg('r0')==24
   ok=accepted();attempts.append(('timer'if inirq[0]else'worker',ok))
   return 0x23022080+len(attempts)*0x40 if ok else 0
  def post(c):
   a=c.reg('r1');assert c.byte(a+4)==8 and c.byte(a+5)==3
   data=bytes(c.uc.mem_read(a+6,8));appfifo.append((3,data));return 0
  def radio(c):
   typ=c.reg('r0');assert typ in (8,9)
   data=bytes(c.uc.mem_read(c.reg('r1'),8))
   ok=accepted();attempts.append(('timer'if inirq[0]else'worker',ok))
   if ok:appfifo.append((typ,data))
   return int(ok)
  if wireless:
   m.stub(0xe088848,value=0);m.stub(0xe088808,effect=radio)
  else:
   m.stub(0xe07ea68,effect=alloc);m.stub(0xe0857d0,effect=post)
  timer=im.u32(0xe06dd68);m.uc.mem_map(timer&~4095,4096)
  def acc():
   return tuple(reversed(sh(m,Y)))
  def irq():
   inirq[0]=True
   m.setreg('sp',S.LAYOUT.stack-0x8000);m.setreg('lr',m.stop|1)
   m.put32(timer+0x140,1)
   m.uc.emu_start(IRQ|1,m.stop,count=20000)
   inirq[0]=False
   assert m.reg('pc')==m.stop and m.u32(timer+0x140)==0
  if first is not None:
   q.produce(m,bytes([0xa0,0xb7])+struct.pack('<hh',*first));m.run(q.THREAD)
   assert acc()==first and attempts==[('worker',False)] and not appfifo
  if wheel:
   # Synthetic pending wheel delta, not a mechanical encoder fixture.
   m.uc.mem_write(0x2300e711,bytes([wheel&255]));m.put32(0x2300d3ac,2)
  q.produce(m,bytes([0xa0,0xb7])+struct.pack('<hh',*second))
  m.setreg('sp',S.LAYOUT.stack);m.setreg('lr',m.stop|1)
  if point:
   hook=m.uc.hook_add(UC_HOOK_CODE,lambda u,p,n,_:u.emu_stop(),begin=point,end=point)
  m.uc.emu_start(q.THREAD|1,m.stop,count=20000)
  if point:
   m.uc.hook_del(hook);assert m.reg('pc')==point,(hex(point),hex(m.reg('pc')))
   assert m.uc.reg_read(UC_ARM_REG_BASEPRI)==0 and m.uc.reg_read(UC_ARM_REG_PRIMASK)==0
   ctx=m.uc.context_save();irq();m.uc.context_restore(ctx);m.ends.add(w.END);m.uc.emu_start(point|1,m.stop,count=20000)
  assert m.reg('pc')==w.END and m.u32(q.Q+32)==0 and acc()==(0,0)
  assert bytes(m.uc.mem_read(Y-4,4))==b'\x42'*4
  assert bytes(m.uc.mem_read(X+2,2))==b'\x81'*2
  if not wireless:
   # Native app's type-3 producer accepts the published records as separate
   # HID ring entries; replay consumer calls while backpressure is absent.
   reset_queue(m,USB_RING,0,wrap,25,3)
   for _,data in appfifo:
    m.uc.mem_write(0x23022580,data)
    assert m.run(USB_PRODUCE,3,0x23022580,8)==1
   assert m.byte(USB_RING+2)==(wrap+len(appfifo))%25
   for i,(_,data) in enumerate(appfifo):
    pos=USB_RING+12+25*((wrap+i)%25)
    native=bytes(m.uc.mem_read(pos,25))
    assert native[0]==16 and native[2]==3
    assert native[5:10]==data[1:6]
    placed.append(native.hex())
  motions=[xy(d[4:8] if wireless else d[2:6])for k,d in appfifo if k!=8]
  wheels=[signed(d[3] if wireless else d[1])for k,d in appfifo if not wireless or k==8]
  return {'xy_total':[sum(v[i]for v in motions)for i in range(2)],'wheel_total':sum(wheels),
          'attempts':attempts,'records':[(k,d.hex())for k,d in appfifo],'native_hid_ring':placed}

def main():
 assert __debug__
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 images={}
 for v,(path,expect)in PINNED.items():
  p=HERE.parent/path;assert sha(p)==expect
  images[v]=Image(p)
 im=images['W134']
 assert sha(HERE.parents[1]/'release'/'W134-FIFO-WIRED'/'W134-RELEASE.hex')==PINNED['W134'][1]
 # The ordinary accumulation and both report paths predate W134, as does
 # the interrupt vector. Do not count as a newly introduced W134 regression.
 for v,old in images.items():
  for addr,n in ((0xe072a7c,0x1bc),(0xe072d64,0x338),(IRQ,0x94),(0xe0676c8,4)):
   assert im.get(addr,n)==old.get(addr,n),(v,hex(addr))
 rows=[]
 for wireless,rate,first,second in itertools.product((False,True),(1,2,4,8),((20,30),(-20,-30),(20,-30)),((5,7),(-5,7),(5,-7))):
  for name,p in [('baseline',None),('x_stale_read',0xe072e56),('x_stale_store',0xe072e66),('y_before_load',0xe072e6a),('y_stale_read',0xe072e6e),('y_stale_store',0xe072e7e),('double_publish',0xe072f42 if wireless else 0xe073042),('after_publish_before_clear',0xe072f46 if wireless else 0xe073046)]:
   r=trial(im,wireless,p,first,second,rate,wrap=24 if wireless else rate%2*24)
   expected=[first[i]+second[i]for i in range(2)]
   if name=='baseline' or name=='y_before_load':want=expected
   elif name.startswith('x_'):want=[expected[0]+first[0],expected[1]]
   elif name.startswith('y_'):want=[expected[0],expected[1]+first[1]]
   else:want=[2*x for x in expected]
   assert r['xy_total']==want,(name,wireless,first,second,r,want)
   rows.append(dict(wireless=wireless,rate_divider=rate,first=first,second=second,phase=name,expected=expected,result=r))
 no_prior=[]
 for version,image in images.items():
  for wireless in (False,True):
   p=0xe072f42 if wireless else 0xe073042
   r=trial(image,wireless,p,None,(5,7))
   assert r['xy_total']==[10,14]
   no_prior.append(dict(version=version,wireless=wireless,result=r))
 scroll=[]
 for wireless,wheel in itertools.product((False,True),(-7,-1,1,7)):
  for p in (None,0xe072f6e if wireless else 0xe073042):
   r=trial(im,wireless,p,None,(5,7),wheel=wheel)
   assert r['wheel_total']==wheel*(2 if p else 1)
   assert r['xy_total']==([10,14] if p and not wireless else [5,7])
   scroll.append(dict(wireless=wireless,wheel=wheel,phase='overlap'if p else'baseline',result=r))
 saturated=[]
 for wireless,(x,y),(a,b) in itertools.product((False,True),((-32768,32767),(32767,-32768),(-1,1),(0,0)),((-32768,32767),(32767,-32768),(1,-1),(-1,1))):
  if (x,y)==(0,0):continue # first no-motion report would not be requested
  r=trial(im,wireless,None,(x,y),(a,b))
  expected=[clamp(x+a),clamp(y+b)]
  assert r['xy_total']==expected,(x,y,a,b,r)
  saturated.append(dict(wireless=wireless,first=[x,y],second=[a,b],expected=expected,result=r))
 refused=[]
 for wireless in (False,True):
  points=(0xe072e56,0xe072e6e,0xe072f42 if wireless else 0xe073042,0xe072f46 if wireless else 0xe073046)
  for point in points:
   r=trial(im,wireless,point,(20,30),(5,7),irq_ok=False)
   assert r['xy_total']==[25,37]
   refused.append(dict(wireless=wireless,point=hex(point),result=r))
 # No firmware candidate. A pairwise atomic accumulator alone cannot fix
 # overlaps once both report paths have captured a valid snapshot.
 result={'offline_only':True,'mmio_accesses_physical':0,'firmware_written':False,
         'baseline_hashes':{v:list(t)for v,t in PINNED.items()},
         'same_native_paths_in_all_three':True,'timer_irq_number':418,
         'model_boundaries':['forced nested IRQ at instruction boundary; actual incidence unmeasured','neutral sensor scaling, stock signed clamp','wired message allocator and FIFO insertion modeled; native app copy and HID ring real','wireless payload accepted at dispatch fixture; no RF transmission/ACK measured','pending wheel delta injected as ordinary simulated state'],
         'counts':{'signed_interleavings':len(rows),'signed_wrong_totals':sum(x['expected']!=x['result']['xy_total']for x in rows),
                   'no_prior_duplicate':len(no_prior),'wheel_cases':len(scroll),'saturation_cases':len(saturated),'rejected_timer_cases':len(refused)},
         'signed':rows,'no_prior':no_prior,'scroll':scroll,'saturation':saturated,'rejected_timer':refused}
 print(json.dumps(result['counts'],indent=2))
 if '--save' in sys.argv:(HERE/'results.json').write_text(json.dumps(result,indent=2),encoding='utf8')
 return result

if __name__=='__main__':main()
