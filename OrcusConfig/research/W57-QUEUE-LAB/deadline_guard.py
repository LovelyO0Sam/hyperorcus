
"""Native timer publication deadline and dual sample-health signature.
No physical sensor access; explicitly model interrupt ordering.
"""
from replay import *
from split_timer_replay import spi,rx
def begin(m,st,fn,i):
 ref(m,st,fn,1,i+1)
 for t,e,n in [(46,48,2),(50,52,2),(91,92,1)]:trigger(m,fn['irq'],st,t);complete(m,st,e,n)
 trigger(m,fn['irq'],st,96)
def finish(m,st,fn,i,total,active=True,step=0):
 st['now']=104;m.put32(spi+0x70c,8);m.put32(spi+0x744,8)
 m.uc.mem_write(rx+4,bytes([0x84 if active else 4,0xb7,step,0,0,0,100,total]))
 m.put32(spi+0x108,1);m.run(0xe06d7a0)
 if not m.byte(FLAG+16):
  trigger(m,fn['irq'],st,106);st['now']=0;m.put32(TIMER+0x140,1);m.run(fn['irq']);m.put32(TIMER+0x140,0)
def check(candidate):
 _,im,fn,_=candidate;cases=0
 for event in ('none','compare','period','both','stage','route','timer'):
  with Arm(im,layout=S.LAYOUT) as m:
   st,sensor=init(m,im,fn,1);begin(m,st,fn,0)
   if event in ('compare','both'):m.put32(TIMER+0x144,1)
   if event in ('period','both'):m.put32(TIMER+0x140,1)
   if event=='stage':byte(m,FLAG+13,4)
   if event=='route':byte(m,motion.TRANSPORT,1)
   if event=='timer':byte(m,M.TIMER_READY,0)
   complete(m,st,107 if event!='none' else 104,8)
   assert len(st['samples'])==(0 if event in ('route','timer') else 1),(event,st['samples'])
   assert bool(m.byte(FLAG+16))==(event!='none'),(event,m.byte(FLAG+16))
   m.run(0xe06d7a0);assert len(st['samples'])==(0 if event in ('route','timer') else 1)
   if event in ('compare','period','both','stage'):
    trigger(m,fn['irq'],st,106)
    m.run(fn['service']);m.put32(TIMER+0x304,0x10000);m.run(fn['worker'])
    assert sensor.reg==sensor.initial and not m.byte(FLAG+2),event
   elif event=='none':
    trigger(m,fn['irq'],st,106);stop(m,fn,sensor)
   cases+=1
 for varied in (True,False):
  with Arm(im,layout=S.LAYOUT) as m:
   st,sensor=init(m,im,fn,1)
   for i in range(64 if varied else 16):
    begin(m,st,fn,i);finish(m,st,fn,i,(i%2) if varied else 7)
    if varied or i<15:assert not m.byte(FLAG+16),(varied,i)
   if varied:stop(m,fn,sensor)
   else:
    assert m.byte(FLAG+16)
    m.run(fn['service']);m.put32(TIMER+0x304,0x10000);m.run(fn['worker'])
    assert sensor.reg==sensor.initial and not m.byte(FLAG+2)
 return dict(native_completion_order_cases=cases,late_valid_sample_once=True,raw_sum_changing_zero_delta_frames=64,constant_both_motion_zero_delta_restore_frames=16,optical_frame_counter=False,hardware_tested=False)
if __name__=='__main__':print(check(mouse()))

