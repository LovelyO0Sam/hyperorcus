from replay import *
import phase_motion_queue_candidate as q
from itertools import product
from phase_queue_w12 import TXQ,TX,seed_tx
from unicorn import UC_HOOK_MEM_WRITE
TAIL=FLAG+96
def init(c):
 c.ends.add(q.INIT_END);c.run(q.INIT);c.ends.remove(q.INIT_END)
 assert c.u32(q.Q+8)==6 and c.u32(q.Q+12)==8
 assert c.u32(q.Q+16)==TAIL and c.u32(q.Q+20)==TAIL+48
 assert c.u32(q.Q+24)==TAIL and c.u32(q.Q+28)==TAIL and c.u32(q.Q+32)==0
def check():
 b,im,fn,_=mouse();cases=0
 with Arm(im,layout=S.LAYOUT) as c:
  samples=[];c.stub(motion.NATIVE_CALLBACK,effect=lambda a:samples.append(bytes(a.uc.mem_read(a.reg('r0'),6))))
  c.ends.add(0xe07ef86)
  for rate,mode,direct,n in product((1,2,4,8),(0,1),(0,1),range(1,9)):
   c.uc.mem_write(FLAG,bytes([0xa5])*96);c.uc.mem_write(TAIL,bytes([0x55])*48);c.uc.mem_write(TAIL+48,b'\xcc'*8);c.uc.mem_write(q.BUF,b'\x6d'*32)
   init(c);q.configure(c,mode,direct,rate);samples.clear();initial=bytes(c.uc.mem_read(FLAG,96))
   for i in range(n):q.produce(c,q.payload(i))
   assert c.u32(q.Q+32)==n and bytes(c.uc.mem_read(TAIL,6*n))==b''.join(q.decode(q.payload(i)) for i in range(n))
   for _ in range(n):c.run(q.THREAD)
   assert samples==[q.decode(q.payload(i)) for i in range(n)]
   assert c.u32(q.Q+32)==0 and bytes(c.uc.mem_read(FLAG,96))==initial and bytes(c.uc.mem_read(TAIL+48,8))==b'\xcc'*8 and bytes(c.uc.mem_read(q.BUF,32))==b'\x6d'*32
   cases+=1
  init(c);q.configure(c,1,0,8);samples.clear()
  for i in range(9):q.produce(c,q.payload(i))
  assert c.u32(q.Q+32)==1;c.run(q.THREAD);assert samples==[q.decode(q.payload(8))]
  # Native radio queue2 init must not overwrite the separate motion backing.
  c.uc.mem_write(TAIL,bytes(range(48)));c.run(0xe0745bc,2)
  assert c.byte(M.QUEUE2+4)==8 and bytes(c.uc.mem_read(TAIL,48))==bytes(range(48))
  # Dequeue all possible head slots with ring 2 actual capacity instead of
  # phase_queue_w12 synthetic 24 for every ring.
  for idx in range(8):
   base=M.QUEUE2;data=bytes(range(12))
   c.uc.mem_write(base,bytes([0,0,(idx+1)%8,idx,8,12]))
   c.put32(base+6,base+10)
   c.uc.mem_write(base+10+idx*12,data)
   c.uc.mem_write(TAIL,bytes(range(48)))
   assert c.run(TX,2,0x23021000,4)==1
   assert bytes(c.uc.mem_read(0x23021000,4))==data[:4] and bytes(c.uc.mem_read(TAIL,48))==bytes(range(48))
  # Fill every native radio ring-2 entry and verify its producer wraps at 8;
  # independent motion snapshots in the reserved tail remain untouched.
  c.run(0xe0745bc,2);c.uc.mem_write(TAIL,bytes(range(48)))
  source=0x23021000;dest=0x23021020
  for i in range(8):
   data=bytes([3,i,i+1,i+2])+bytes(8);c.uc.mem_write(source,data)
   assert c.run(0x23004c54,2,source,12)==1
  assert c.byte(M.QUEUE2)==1 and c.run(0x23004c54,2,source,12)==0
  for i in range(8):
   c.uc.mem_write(dest,bytes(16))
   assert c.run(0x23004d1c,2,dest,dest+12)==1
   assert bytes(c.uc.mem_read(dest,3))==bytes([i,i+1,i+2]) and c.byte(dest+12)==3
  assert bytes(c.uc.mem_read(TAIL,48))==bytes(range(48)) and c.byte(M.QUEUE2+1)==1
 # Startup order: native radio initializer and patched state initializer
 # may run before or after motion queue initialization; preserve the tail in both.
 for motion_first in (False,True):
  with Arm(im,layout=S.LAYOUT) as c:
   c.uc.mem_write(TAIL,bytes(range(48)))
   if motion_first:init(c)
   for selector in (0,1,2):c.run(b.symbols['w16_lab_init'],selector)
   if not motion_first:init(c)
   assert bytes(c.uc.mem_read(TAIL,48))==bytes(range(48)) and c.byte(M.QUEUE2+4)==8
   assert c.u32(q.Q+16)==TAIL and c.u32(q.Q+20)==TAIL+48
 # The experiment state lifecycle must never touch the new queue area.
 from unicorn import UC_HOOK_MEM_READ
 from probe_gate_replay import stages
 from replay import init as phase_init
 for mode in (1,2,11,12,13,14,15,16):
  with Arm(im,layout=S.LAYOUT) as m:
   if mode>=11:m.uc.mem_map(0x5f938000,4096)
   accesses=[]
   m.uc.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:accesses.append((a,p,z)),begin=TAIL,end=TAIL+47)
   m.uc.mem_write(TAIL,bytes(range(48)))
   st,sensor=phase_init(m,im,fn,mode)
   ref(m,st,fn,1 if mode%2 else 3,1)
   for t,e,n in stages(mode,True):
    trigger(m,fn['irq'],st,t)
    if t==56 and (mode>=15 and m.byte(FLAG+91)==25):n=0
    if n:complete(m,st,e,n)
   stop(m,fn,sensor)
   assert not accesses and bytes(m.uc.mem_read(TAIL,48))==bytes(range(48)),(mode,accesses)
 # The same producer/consumer exchange after relocation, including a
 # blocked waiter and an error from the native blocking get.
 from unicorn import UC_HOOK_CODE
 from unicorn.arm_const import UC_ARM_REG_BASEPRI
 with Arm(im,layout=S.LAYOUT) as c:
  out=[];c.stub(motion.NATIVE_CALLBACK,effect=lambda a:out.append(bytes(a.uc.mem_read(a.reg('r0'),6))))
  init(c);q.configure(c,1,0,8);q.produce(c,q.payload(0))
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
   init(c);q.configure(c,mode,direct,rate);c.put32(q.Q,tcb);c.put32(tcb+0x10,dest);c.uc.mem_write(dest,b'\xcc'*8);out.clear()
   q.produce(c,q.payload(7));assert not out and c.u32(q.Q+32)==0 and bytes(c.uc.mem_read(dest,8))==q.decode(q.payload(7))+b'\xcc'*2
  calls=[];c.ends.add(0xe07ef86);out.clear()
  def get(a):
   calls.append(1)
   if len(calls)==1:return 0xffffffdd
   a.uc.mem_write(a.reg('r1'),q.decode(q.payload(8)));return 0
  c.stub(0x0e07d494,effect=get);c.run(q.THREAD);assert out==[q.decode(q.payload(8))] and len(calls)==2
 return dict(backlog_cases=cases,capacity=8,overflow_on_ninth=True,native_ring2_init=True,ring2_dequeue_cases=8,ring2_full_push_pop=True,phase_lifecycle_isolation_cases=8,startup_order_cases=2,preemption_preserves_order=True,blocked_waiter_cases=16,failed_get_protected=True,physical_tested=False)
if __name__=='__main__':print(check())
