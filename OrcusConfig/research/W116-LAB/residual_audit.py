"""Residual USB queue provenance audit; no firmware writes."""
from verify116 import *
from phase_hid_record_init_candidate import D
def late_peek(im):
 # Existing native completion interleave between FIRST's head peek and
 # subsequent busy test. No descriptor identity is carried from peek.
 with Arm(im,layout=S.LAYOUT)as m:
  f=life.Fixture(m);f.reset(1,1,2,0,1,'ok',True)
  # Use existing synthetic pending completion boundary from W3 fixture.
  before=bytes(m.uc.mem_read(w3.Q+12+4,8))
  assert m.preempt((FIRST,()),(life.COMPLETE,()),0xe06e0e6)
  assert m.byte(w3.Q+1)==1 and len(f.pending)==1
  now=f.pending[0][1]
  assert now==before
  return dict(delivered_stale_peek=now.hex(),queue_empty=True,retained_submission=True)
def direct_then_queue(im):
 # Run the stock direct-source call path from immediately before its
 # original empty-queue test, then actual ordinary producer and native
 # descriptor completion. The report submitted while empty is not a
 # queue-owned head.
 with Arm(im,layout=S.LAYOUT)as m:
  f=life.Fixture(m);f.reset(0,0,2,0,1,'ok',True)
  m.setreg('r6',1);m.setreg('r3',0x42);m.uc.mem_write(S.LAYOUT.stack+3,b'\x42')
  m.ends.add(0x23002906);m.run(0x230028e0);m.ends.remove(0x23002906)
  assert m.reg('pc')==0x23002906 and len(f.pending)==1
  assert f.pending[0][1]==b'\x42'+bytes(7) and m.byte(w3.Q+1)==1
  # Motion record queued before hardware completion of direct report.
  payload=bytes([0x91,0x82,1,2,3,4,5,6]);m.uc.mem_write(D,payload)
  m.uc.mem_write(0x2300e1f7,b'\x05')
  m.uc.mem_write(SPECS['mouse']['rate'],b'\x08')
  m.run(SPECS['mouse']['entry'],3,D,8)
  assert m.byte(w3.Q+1)==0 and len(f.pending)==1
  queued=bytes(m.uc.mem_read(w3.Q+12+4,8))
  assert queued!=f.pending[0][1]
  f.consume()
  # Stock completion unconditionally drops current queue head when
  # the busy marker is 1, regardless of whether it came from a direct or
  # queued report. This test must not be used to claim a changed policy.
  assert m.byte(w3.Q+1)==1 and not f.pending
  return dict(direct_sent=(b'\x42'+bytes(7)).hex(),queued_before_completion=queued.hex(),queued_lost_without_submit=True,pending_after=0,hardware_tested=False)
def life_call(m,event,sp):
 m.uc.mem_write(life.MESSAGE,bytes([event]));m.setreg('sp',sp);m.setreg('lr',m.stop|1)
 m.setreg('r0',0);m.setreg('r1',life.MESSAGE);m.uc.emu_start(life.LIFE|1,m.stop,count=100000)
 assert m.reg('pc')==m.stop
def disconnect(im):
 with Arm(im,layout=S.LAYOUT)as m:
  f=life.Fixture(m);f.reset(0,1,2,0,1,'ok',True)
  m.run(FIRST);assert m.u32(BUSY)==1 and len(f.pending)==1
  f.lifecycle(1);after=(m.u32(BUSY),m.byte(life.MODE),len(f.pending))
  f.lifecycle(5);reconnect=(m.u32(BUSY),m.byte(life.MODE),len(f.pending))
  assert after==(1,0,0) and reconnect==(0,2,0)
  return dict(after_disconnect=after,after_configure=reconnect)
def stale_release(im,modern):
 # Forced native lifecycle reset + successful submission before previous
 # errored caller finishes its own release loop. Not actual proven schedule.
 with Arm(im,layout=S.LAYOUT)as m:
  f=life.Fixture(m);f.reset(0,0,2,0,1,'enqueuefail',True)
  m.uc.mem_write(P1,A);m.uc.mem_write(P2,B)
  stop=0xe06eabe if modern else 0xe06eac2
  pending=pause(m,ENTRY,stop,(P1,8))
  assert m.u32(BUSY)==1 and not f.pending and m.reg('r0')!=0
  life_call(m,1,S.LAYOUT.stack-0x1000)
  life_call(m,5,S.LAYOUT.stack-0x1000)
  assert m.u32(BUSY)==0 and m.byte(life.MODE)==2
  f.result='ok';m.setreg('sp',S.LAYOUT.stack-0x1000);m.setreg('lr',m.stop|1)
  m.setreg('r0',P2);m.setreg('r1',8);m.uc.emu_start(ENTRY|1,m.stop,count=100000)
  assert m.reg('pc')==m.stop and m.u32(BUSY)==1 and len(f.pending)==1
  resume(m,pending,stop)
  assert m.u32(BUSY)==0 and len(f.pending)==1
  return dict(stale_failure_releases_new_owner=True,new_descriptor_still_pending=True,busy_cleared=0,model_only=True)
def main():
 old=baseline();b,new=build()
 a=late_peek(old);x=late_peek(new);assert a==x
 c=direct_then_queue(old);y=direct_then_queue(new);assert c==y
 r=disconnect(old);assert r==disconnect(new)
 t=stale_release(old,False);assert t==stale_release(new,True)
 report=dict(stale_peek=a,direct_report_epoch=c,disconnect_busy_lifecycle=r,stale_failure_release=t,both_images_same=True,model_only=True,actual_hardware_schedule=False,firmware_generated=False)
 (LAB/'residual-audit.json').write_text(json.dumps(report,indent=2)+'\n','utf-8');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
