"""No-snapshot bank-select failure recovery, actual Thumb, synthetic SPI only."""
from replay import *
from config_worker_replay import config_ops
from timer_sequence_replay import PERIODIC_PTR
from unicorn.arm_const import UC_ARM_REG_PRIMASK
import itertools

def setup(m,im,fn):
 st=setup_case(m,im,period=115,active=0);m.uc.mem_write(FLAG,bytes(96));byte(m,M.DIVIDER,1);byte(m,M.SENSOR_READY,1)
 sensor=Sensor();ops=[];posts=[];periodic=[]
 def w(c):
  ops.append(('w',c.reg('r0'),c.reg('r1'),m.byte(FLAG+2)));return sensor.write(c)
 def r(c):
  ops.append(('r',c.reg('r0'),0,m.byte(FLAG+2)));return sensor.read(c)
 m.stub(S.WRITE,effect=w);m.stub(S.READ,effect=r);m.stub(M.SENSOR_POST,effect=lambda c:posts.append(c.reg('r0')) or 0)
 m.stub(0xe07efbc,effect=lambda c:periodic.append(True) or 0)
 return sensor,ops,posts,periodic

def check(candidate):
 b,im,fn,_=candidate;n=len(config_ops()[0])//4-1;cases=0;retries=0
 assert n==13
 periodic_entry=im.u32(PERIODIC_PTR)&~1
 for mode,pos,mask,cleanup in itertools.product((1,3),range(1,n+1),(0,1),(False,True)):
  with Arm(im,layout=S.LAYOUT) as m:
   sensor,ops,posts,periodic=setup(m,im,fn);byte(m,motion.TRANSPORT,int(mode==3));sensor.fail={pos,pos+1} if cleanup else {pos}
   m.uc.reg_write(UC_ARM_REG_PRIMASK,mask);assert command(m,fn,mode)[0]==0xa0;m.run(fn['worker'])
   assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask and not m.byte(FLAG) and not m.byte(FLAG+1)
   assert all(x[3]==1 for x in ops),ops
   assert all(x[0]=='r' or x[1]==127 for x in ops) and sensor.reg==sensor.initial
   assert m.byte(FLAG+2)==int(cleanup)
   assert m.byte(FLAG+40)==(2 if cleanup else 0)
   m.run(periodic_entry);assert bool(periodic)==(not cleanup)
   if cleanup:
    assert m.byte(FLAG+47)==1;assert len(posts)==1
    sensor.fail=None
    for _ in range(65):m.run(fn['service'])
    assert len(posts)==2 and m.byte(FLAG+41)==1
    before=len(ops);m.run(fn['worker']);assert ops[before:]==[('w',127,0,1)]
    assert sensor.bank==0 and sensor.reg==sensor.initial and not any(m.byte(FLAG+k) for k in (0,1,2,40,42,47))
    m.run(periodic_entry);assert periodic==[True];retries+=1
   else:assert sensor.bank==0 and sensor.reg==sensor.initial
   assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask;cases+=1
 # Repeated Bank-0 failure remains bounded and isolated; later explicit OFF
 # still restores through the same worker, without a guessed register value.
 with Arm(im,layout=S.LAYOUT) as m:
  sensor,ops,posts,periodic=setup(m,im,fn);sensor.fail=set(range(4,100));assert command(m,fn,1)[0]==0xa0;m.run(fn['worker'])
  for _ in range(2):m.run(fn['worker'])
  assert m.byte(FLAG+47)==3 and m.byte(FLAG+42)==4 and not m.byte(FLAG+40) and m.byte(FLAG+2)
  nposts=len(posts)
  for _ in range(100):m.run(fn['service']);m.run(periodic_entry)
  assert len(posts)==nposts and not periodic
  sensor.fail=None;assert command(m,fn,0)[0]==0xa0;m.run(fn['worker'])
  assert not m.byte(FLAG+2) and sensor.bank==0 and sensor.reg==sensor.initial
  m.run(periodic_entry);assert periodic==[True]
 return dict(capture_failure_cases=cases,automatic_bank0_retries=retries,capture_isolates_periodic_motion=True,only_bank_select_writes_when_snapshot_invalid=True,bounded_lockout_and_recovery=True,hardware_tested=False)
if __name__=='__main__':print(check(mouse()))
