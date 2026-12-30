"""R26 52-bit timestamp, native RAM isolation, no physical-device access."""
from pair import *
from native_guard import ram
from unicorn.arm_const import UC_ARM_REG_PRIMASK
from probes import epoch
from unittest.mock import patch

def check(im):
 cases=0;stale=0;masked=0;reset=0
 for mask in (0,1):
  for origin in (1000,0xfffffff0,0x100000010,0x123456789abc,0xffffffffff00):
   with Arm(im,layout=R.LAYOUT) as d:
    for base in (R_TIMER,RADIO,DPPI,GRTC&~4095,R.TIMER):d.uc.mem_map(base,4096)
    d.uc.mem_write(0x23004443,b'\x80');d.uc.mem_write(QUEUE,bytes([0,1,0,0,25]));d.uc.mem_write(0x2300456b,b'\x00');d.ends.add(ram(0xe0c5498))
    def now(t):
     d.put32(GRTC,t&0xffffffff);d.put32(GRTC+4,(t>>32)&0xfffff)
    writes=[]
    def watch(u,a,p,n,v,x):writes.append((p,n,u.reg_read(UC_ARM_REG_PRIMASK)))
    for addr in (STAMP,EPOCH_HI16,EPOCH_META):d.uc.hook_add(UC_HOOK_MEM_WRITE,watch,begin=addr,end=addr)
    d.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
    for i,t in [(3,origin-125),(4,origin)]:
     now(t);d.run(SERVICE,0,0,0x23021000,i)
     assert d.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
    assert epoch(d)==(origin,True) and len(writes)==6 and all(v==1 for p,n,v in writes),(origin,writes,epoch(d))
    masked+=len(writes)
    def ack(t):
     d.uc.mem_write(R_SEQ,bytes(2));now(t);d.put32(R_TIMER+0x554,24)
     d.uc.mem_write(RX_STATE+0x109,bytes([7,0,0xe2])+bytes(13));d.setreg('r2',0);d.setreg('r4',RX_STATE);d.setreg('r5',0);d.setreg('r7',1);d.setreg('r8',R_SEQ+1);d.run(ram(0xe0c5460))
     assert d.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
     return bytes(d.uc.mem_read(RX_ACK,7))
    assert ack(origin+64)==bytes.fromhex('0600a8de30045c')
    for gap in (32768,8388608,2**32,2**40,2**48,2**51):
     assert ack(origin+64+gap)[0]==2,(origin,gap)
     stale+=1
    # Counter rollback/wrap cannot be accepted as a young sample.
    assert ack(64)[0]==2
    # Native startup clears the stamp word; stale metadata cannot validate zero.
    d.uc.mem_write(R.ENABLE,b'\x01');d.run(0xe0b1b90);assert d.u32(STAMP)==0 and ack(origin+64)[0]==2
    reset+=1;cases+=1
 return dict(cases=cases,old_alias_intervals_rejected=stale,masked_publication_writes=masked,entry_primask_preserved=True,native_resets=reset,full_52bit_time=True,physical_validation=False)

def isolate(im,mouse_im):
 import phase_queue_w12 as q
 baseline_ctor=q.spi.Arm;touch=[];seen=0
 def monitored(image,layout):
  nonlocal seen
  c=baseline_ctor(image,layout=layout)
  if layout==R.LAYOUT:
   seen+=1
   def guard(u,a,p,n,v,x):
    if any(p<addr+2 and p+n>addr for addr in (EPOCH_HI16,EPOCH_META)):touch.append((p,n,v))
   for addr in (EPOCH_HI16,EPOCH_META):c.uc.hook_add(UC_HOOK_MEM_WRITE,guard,begin=addr-4,end=addr+2)
  return c
 with patch.object(q.spi,'Arm',monitored):
  rings=q.queues(im,False)
  pipes=q.pipeline(mouse_im,im)
 assert len(rings)==5400 and len(pipes)==48 and seen==2 and not touch,(seen,touch[:20])
 return dict(normal_ring_cases=len(rings),native_pipeline_cases=len(pipes),retired_absolute_words_written_by_unrelated_paths=len(touch))
if __name__=='__main__':print(check(receiver(baseline())))
