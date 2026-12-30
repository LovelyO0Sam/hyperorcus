from replay import *
import phase_motion_queue_candidate as q
from itertools import product
def packed(raw):
 d=q.decode(raw)
 assert len(d)==6 and d[0]<2 and d[1]<2
 return d[2:]+bytes([d[0]|d[1]<<1])
def check():
 b,im,fn,_=mouse();cases=0;out=[]
 with Arm(im,layout=S.LAYOUT) as c:
  c.stub(motion.NATIVE_CALLBACK,effect=lambda a:out.append(bytes(a.uc.mem_read(a.reg('r0'),6))))
  c.ends.add(0x0e07ef86)
  for rate,mode,direct,n in product((1,2,4,8),(0,1),(0,1),range(1,7)):
   c.uc.mem_write(q.BUF,b'\x55'*32);c.uc.mem_write(q.NEXT,b'\xbb'*4)
   q.init(c,(5,6));q.configure(c,mode,direct,rate);out.clear()
   samples=[q.payload(i) for i in range(n)]
   for data in samples:q.produce(c,data)
   assert c.u32(q.Q+32)==n and bytes(c.uc.mem_read(q.BUF,5*n))==b''.join(map(packed,samples))
   for _ in samples:c.run(q.THREAD)
   assert out==list(map(q.decode,samples)) and c.u32(q.Q+32)==0 and bytes(c.uc.mem_read(q.NEXT,4))==b'\xbb'*4
   cases+=1
  # All possible status bytes; 4 observation variants and full-range signed motion.
  exhaustive=0
  for status,obs in product(range(256),(0,0xb7,0xbf,255)):
   q.init(c,(5,6));q.configure(c,1,0,8);out.clear()
   raw=bytes([status,obs])+bytes.fromhex('0180ff7f');q.produce(c,raw)
   assert bytes(c.uc.mem_read(q.BUF,5))==packed(raw)
   c.run(q.THREAD);assert out==[q.decode(raw)]
   exhaustive+=1
  q.init(c,(5,6));q.configure(c,1,0,8);out.clear()
  for i in range(7):q.produce(c,q.payload(i))
  assert c.u32(q.Q+32)==1
  c.run(q.THREAD);assert out==[q.decode(q.payload(6))]
  for i in range(24):
   q.produce(c,q.payload(i));c.run(q.THREAD);assert out[-1]==q.decode(q.payload(i))
  assert bytes(c.uc.mem_read(q.NEXT,4))==b'\xbb'*4
 # Worker A dequeued, producer B preempted before callback. Verify independent stack payload.
 from unicorn import UC_HOOK_CODE
 from unicorn.arm_const import UC_ARM_REG_BASEPRI
 with Arm(im,layout=S.LAYOUT) as c:
  out=[];c.stub(motion.NATIVE_CALLBACK,effect=lambda a:out.append(bytes(a.uc.mem_read(a.reg('r0'),6))))
  q.init(c,(5,6));q.configure(c,1,0,8);q.produce(c,q.payload(0))
  c.setreg('sp',S.LAYOUT.stack);c.setreg('lr',c.stop|1)
  hook=c.uc.hook_add(UC_HOOK_CODE,lambda u,pc,n,_:u.emu_stop(),begin=0xe07ef7c,end=0xe07ef7c)
  c.uc.emu_start(q.THREAD|1,c.stop,count=100000);c.uc.hook_del(hook)
  assert c.reg('pc')==0xe07ef7c and c.u32(q.Q+32)==0
  ctx=c.uc.context_save();c.uc.mem_write(q.INPUT,q.payload(1));c.setreg('sp',S.LAYOUT.stack-0x8000);c.setreg('lr',c.stop|1);c.setreg('r0',q.INPUT);c.setreg('r1',6)
  c.uc.emu_start(q.PRODUCER|1,c.stop,count=100000);assert c.reg('pc')==c.stop and c.u32(q.Q+32)==1
  c.uc.context_restore(ctx);c.ends.add(0xe07ef86);c.uc.emu_start(0xe07ef7d,c.stop,count=100000)
  assert out==[q.decode(q.payload(0))]
  c.run(q.THREAD);assert out==[q.decode(q.payload(0)),q.decode(q.payload(1))]
 with Arm(im,layout=S.LAYOUT) as c:
  tcb=0x23021000;dest=0x23021100;out=[]
  c.stub(motion.NATIVE_CALLBACK,effect=lambda a:out.append(bytes(a.uc.mem_read(a.reg('r0'),6))))
  for addr in (0x0e0855e2,0x0e085c28,0x0e085a66):c.stub(addr,value=0)
  def unlock(a):a.uc.reg_write(UC_ARM_REG_BASEPRI,a.reg('r1'));return 0
  c.stub(0x0e07e098,effect=unlock)
  for mode,direct,rate in product((0,1),(0,1),(1,2,4,8)):
   q.init(c,(5,6));q.configure(c,mode,direct,rate);c.put32(q.Q,tcb);c.put32(tcb+0x10,dest);c.uc.mem_write(dest,b'\xcc'*8);out.clear()
   q.produce(c,q.payload(7));assert not out and c.u32(q.Q+32)==0 and bytes(c.uc.mem_read(dest,8))==packed(q.payload(7))+b'\xcc'*3
  calls=[];c.ends.add(0x0e07ef86);out.clear()
  def get(a):
   calls.append(1)
   if len(calls)==1:return 0xffffffdd
   a.uc.mem_write(a.reg('r1'),packed(q.payload(8)));return 0
  c.stub(0x0e07d494,effect=get);c.run(q.THREAD);assert out==[q.decode(q.payload(8))] and len(calls)==2
 return dict(backlog_cases=cases,status_cases=exhaustive,capacity=6,overflow_on_seventh=True,wrap_cases=24,preemption_preserves_order=True,blocked_waiter_cases=16,failed_get_protected=True,physical_tested=False)
if __name__=='__main__':print(check())
