# Native Thumb GPIO-to-short-SPI checks on mocked MMIO only.
from sof_preempt_guard import *
from unicorn import UC_HOOK_MEM_READ
def trial(c,runner,mode,delay,level,mask):
 b,im,fn,_=c
 with Arm(im,layout=S.LAYOUT) as m:
  m.uc.mem_map(0x5f938000,4096);st,sensor=runner(m,im,fn,mode);ref(m,st,fn,1 if mode%2 else 3,1)
  setup_stage(m,st,fn,mode,91)
  m.uc.reg_write(UC_ARM_REG_PRIMASK,mask);m.put32(0x5f93800c,level<<8)
  count=[0];hit=[];starts=[]
  def code(u,a,n,x):count[0]+=1
  def read(u,access,a,n,v,x):
   hit.append(1)
   if delay=='period':m.put32(TIMER+0x140,1)
   else:st['now']=91+delay
  def start(u,access,a,n,v,x):
   if v==1:starts.append(count[0])
  m.uc.hook_add(UC_HOOK_CODE,code)
  m.uc.hook_add(UC_HOOK_MEM_READ,read,begin=0x5f93800c,end=0x5f93800c)
  m.uc.hook_add(UC_HOOK_MEM_WRITE,start,begin=spi,end=spi)
  n=len(st['starts']);trigger(m,fn['irq'],st,91)
  launched=len(st['starts'])>n
  assert hit==[1] and bool(starts)==launched and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
  if not launched:
   assert m.byte(FLAG+16)==1 and not m.byte(FLAG+12) and m.u32(TIMER+0x544)==0
   finish(m,st,fn,sensor,91,False)
   return False,None,None
  assert m.byte(FLAG+87)==level and not m.byte(FLAG+16)
  return True,st['starts'][-1],starts[0]
def compare_windows(old,new):
 ob,oi,_,_=old;nb,ni,_,_=new
 cases=0
 with Arm(oi,layout=S.LAYOUT) as a, Arm(ni,layout=S.LAYOUT) as z:
  for m in (a,z):
   m.uc.mem_map(TIMER&~4095,4096);m.put32(TIMER+0x540,125)
  for detector,pre,post,bits,streak,direction in itertools.product((2,3),(0,1),(0,1),range(8),(0,7,15,224,240),(24,26)):
   for m,b in ((a,ob),(z,nb)):
    m.uc.mem_write(FLAG,bytes(96));m.setreg('r4',FLAG);m.setreg('r5',TIMER)
    for k,v in {12:1,56:0,86:detector,37:0,87:pre,88:bits,89:streak,90:(2<<5)|direction,91:25,92:255,93:255,94:254,95:255}.items():byte(m,FLAG+k,v)
    m.run(b.symbols['w23_window'],post)
   assert bytes(a.uc.mem_read(FLAG,96))==bytes(z.uc.mem_read(FLAG,96)),(detector,pre,post,bits,streak,direction)
   cases+=1
 return cases
def check(c):
 p=HERE.parent/'W46-R27';old=load('w46_pre_old',p/'mouse23.py').mouse();oi=load('w46_pre_replay',p/'replay.py').init
 valid=0;reject=0;savings=[]
 for mode,delay,level,mask in itertools.product((11,12,13,14,15,16),(0,1,2,3,'period'),(0,1),(0,1)):
  a=trial(old,oi,mode,delay,level,mask);z=trial(c,init,mode,delay,level,mask)
  assert a[:2]==z[:2] and z[0]==(delay in (0,1)),(mode,delay,level,mask,a,z)
  if z[0]:
   assert a[2]>z[2];savings.append(a[2]-z[2]);valid+=1
  else:reject+=1
 equivalence=compare_windows(old,c)
 return dict(window_equivalence_cases=equivalence,valid_boundary_cases=valid,late_or_pending_rejected=reject,min_native_instructions_saved=min(savings),max_native_instructions_saved=max(savings),physical_latency_measured=False)
if __name__=='__main__':print(check(mouse()))
