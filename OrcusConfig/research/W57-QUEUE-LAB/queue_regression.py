"""W56 stock notification producer versus W57 full motion sample. No hardware I/O."""
from replay import *
from start_deadline import load
import phase_motion_queue_candidate as q
from unicorn.arm_const import UC_ARM_REG_BASEPRI
from itertools import product
def check():
 old=load('w56_queue_baseline',HERE.parent/'W56-R27'/'mouse23.py').mouse()[1]
 new=mouse()[1]
 result={'backlog':q.backlog(old,new,Arm,S),'interleave_old':q.interleave(old,False,Arm,S),'interleave_new':q.interleave(new,True,Arm,S)}
 cases=0
 for image,modern in ((old,False),(new,True)):
  with Arm(image,layout=S.LAYOUT) as c:
   tcb=0x23021000;dest=0x23021100;callback=[]
   c.stub(motion.NATIVE_CALLBACK,effect=lambda a:callback.append(bytes(a.uc.mem_read(a.reg('r0'),6))))
   for addr in (0x0e0855e2,0x0e085c28,0x0e085a66):c.stub(addr,value=0)
   def unlock(a):a.uc.reg_write(UC_ARM_REG_BASEPRI,a.reg('r1'));return 0
   c.stub(0x0e07e098,effect=unlock)
   for mode,direct,rate in product((0,1),(0,1),(1,2,4,8)):
    q.init(c,(6,5) if modern else (4,8));q.configure(c,mode,direct,rate)
    c.put32(q.Q,tcb);c.put32(tcb+0x10,dest);c.uc.mem_write(dest,b'\xcc'*8);callback.clear()
    q.produce(c,q.payload(7))
    want=q.decode(q.payload(7))+b'\xcc'*2 if modern else b'\xff\0\0\0'+b'\xcc'*4
    assert c.u32(q.Q+32)==0 and not callback and bytes(c.uc.mem_read(dest,8))==want
    cases+=1
   copied=[];c.ends.add(0x0e07ef86);callback.clear();q.configure(c,1,0,8)
   def get(a):
    copied.append(1)
    if len(copied)==1:return 0xffffffdd
    a.uc.mem_write(a.reg('r1'),q.decode(q.payload(8)) if modern else b'\xff\0\0\0');return 0
   c.stub(0x0e07d494,effect=get);c.uc.mem_write(q.SAMPLE,q.decode(q.payload(7)))
   c.run(q.THREAD)
   assert callback==[q.decode(q.payload(8 if modern else 7))] and len(copied)==(2 if modern else 1)
 result['waiter_cases']=cases;result['failed_get_protected']=True;result['physical_tested']=False
 return result
if __name__=='__main__':print(check())
