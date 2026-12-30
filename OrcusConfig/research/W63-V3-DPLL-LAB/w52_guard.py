"""ORCUS W52: reproduce the W51 status, short SPI and acquired-lead errors."""
from bank_recovery import setup
from sof_preempt_guard import *

def check(c):
 p=HERE.parent/'W51-R27'
 old=load('w51_reference_guard',p/'mouse23.py').mouse()
 prev=load('w51_reference_init',p/'replay.py').init
 cases=lead=0
 for candidate,runner in ((old,prev),(c,init)):
  b,im,fn,_=candidate;new=candidate is c
  for dirty in (False,True):
   with Arm(im,layout=S.LAYOUT) as m:
    sensor,*_=setup(m,im,fn)
    sensor.fail=set(range(4,100)) if dirty else {4}
    assert command(m,fn,1)[0]==0xa0
    for _ in range(3 if dirty else 1):m.run(fn['worker'])
    status=command(m,fn)[6:]
    assert status[9]==4 and m.byte(FLAG+2)==int(dirty)
    assert status[5]==(2 if new and dirty else 0)
    if dirty:
     assert command(m,fn,1)[0]==0xa2
     sensor.fail=None;assert command(m,fn,0)[0]==0xa0
     m.run(fn['worker']);assert sensor.bank==0 and sensor.reg==sensor.initial
     assert command(m,fn)[8:16]==bytes(8)
  for mode,t,event,mask in itertools.product((1,2,11,12,13,14,15,16),(46,50),(0x140,0x144),(0,1)):
   with Arm(im,layout=S.LAYOUT) as m:
    if mode>=11:m.uc.mem_map(0x5f938000,4096)
    st,sensor=runner(m,im,fn,mode);ref(m,st,fn,1 if mode%2 else 3,1)
    m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
    for now in (46,50):
     trigger(m,fn['irq'],st,now)
     if now==t:m.put32(TIMER+event,1)
     complete(m,st,now+2,2)
     if now==t:break
    assert m.byte(FLAG+16)==int(new) and m.byte(FLAG+14)==int(not new)
    assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
    if new:
     m.put32(TIMER+event,0)
     trigger(m,fn['irq'],st,m.u32(TIMER+0x544))
     finish(m,st,fn,sensor,t,False);cases+=1
  for u,err in itertools.product((24,26),(-128,-2,-1,0,1,2,127)):
   with Arm(im,layout=S.LAYOUT) as m:
    m.uc.mem_map(0x5f938000,4096)
    st,sensor=runner(m,im,fn,16);ref(m,st,fn,3,1)
    for k,v in {91:u,90:u,77:1,63:0,62:0,85:1,76:64,80:64,82:err&255}.items():byte(m,FLAG+k,v)
    trigger(m,fn['irq'],st,46);complete(m,st,48,2);trigger(m,fn['irq'],st,50)
    ok=not new or abs(err)<=1
    assert st['starts'][-1]==('c2%02x'%u if ok else 'c040')
    assert m.byte(FLAG+90)>>5==int(ok)
    if new:lead+=1
 return dict(nominal_late_end_restored=cases,lead_rechecks=lead,dirty_status_visible=True,hardware_tested=False)
if __name__=='__main__':print(check(mouse()))
