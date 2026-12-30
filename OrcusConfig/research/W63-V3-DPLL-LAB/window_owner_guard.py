# Native owner/fault test on mocked hardware.
from sof_preempt_guard import *
from vote_atomic import seed
def trial(c,runner,mode):
 b,im,fn,_=c
 with Arm(im,layout=S.LAYOUT) as m:
  m.uc.mem_map(0x5f938000,4096);st,sensor=runner(m,im,fn,mode);ref(m,st,fn,1,1)
  byte(m,FLAG+89,7);byte(m,FLAG+90,26)
  for t,e,n,lv in [(46,48,2,0),(50,52,2,0),(56,58,0 if (fn.get('conditional_track') or fn.get('passive_probe') and mode in (13,14)) else 2,1),(74,0,0,0),(84,0,0,0),(91,92,1,0),(96,104,8,0)]:
   m.put32(0x5f93800c,lv<<8);trigger(m,fn['irq'],st,t)
   if n:complete(m,st,e,n)
  m.put32(0x5f93800c,1<<8);st['now']=106;m.put32(TIMER+0x144,1);n=len(st['starts'])
  assert m.preempt((fn['irq'],()),(fn['sof'],(10,)),b.symbols['w23_window'])
  assert not m.byte(FLAG+12) and m.byte(FLAG+16)==1 and m.u32(TIMER+0x544)==0 and len(st['starts'])==n
  return (m.byte(FLAG+94),m.byte(FLAG+91),m.byte(FLAG+90),m.byte(FLAG+89))
def check(c):
 p=HERE.parent/'W45-R27';old=load('w45_owner_old',p/'mouse23.py').mouse();oi=load('w45_owner_replay',p/'replay.py').init
 for mode in (13,15):
  a=trial(old,oi,mode);z=trial(c,init,mode)
  assert (a[0]==1 if mode==13 else a[1]==26),a
  assert z==(0,25,26,0),z
 b,im,fn,_=c;count=0
 for kind,mask,owner,fault in itertools.product(('center','vote','pulse','flat','reset','probe'),(0,1),(0,1,2),(0,1)):
  if owner==1 and fault==0:continue
  with Arm(im,layout=S.LAYOUT) as m:
   arg=seed(m,kind,mask);byte(m,FLAG+12,owner);byte(m,FLAG+16,fault);budget=m.byte(FLAG+90)
   m.run(b.symbols['w23_window'],arg)
   assert m.byte(FLAG+90)==budget and m.byte(FLAG+91)==25 and m.byte(FLAG+89)==0 and m.byte(FLAG+94)==0 and m.byte(FLAG+16)==fault
   assert m.reg('r4')==FLAG and m.reg('r3')==0x12345678 and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
   count+=1
 return dict(old_revocation_failures=2,new_preemption_cases=2,invalid_owner_fault_cases=count,physical_validation=False)
if __name__=='__main__':print(check(mouse()))
