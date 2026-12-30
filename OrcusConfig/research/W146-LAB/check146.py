"""Offline ordinary mouse input lifecycle audit. No device, updater, firmware
generation, security state access, or real peripheral operations.
All sensor and timer events below are synthetic Unicorn observations.
"""
from pathlib import Path
import sys,json,struct,itertools
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"W145-LAB"))
from audit import (Arm,S,Image,q,w,T,sha,pinned,install,instructions,
                   DESC,CONF,REPORT_DIV,REPORT_COUNT,REPORT,UC_HOOK_CODE)
from phase_spi_tx_init_candidate import setup,spi,tx,rx
from ORCUS import mouse as M

BUSY=0x2300e1f1
READY=0x2300bb80
COMPLETE=0x2300bb84
RESET=0xe072a20
SHUTDOWN=0xe06d538
SHUTDOWN_END=0xe06d5e4
NATIVE_CB=0xe072d64
OLD_DATA=bytes([0xa8,0xb7])+struct.pack("<hh",35,-29)
FRESH_DATA=bytes([0xa0,0xb7])+struct.pack("<hh",-11,17)
def size(m):return m.u32(q.Q+32)

def coverage():
 r=HERE.parent
 result={}
 for path in ("W134-LAB/motion.json","W134-LAB/spi-regression.json","W134-LAB/regression.json",
              "W135-LAB/native-differential.json","W139-LAB/native-results.json",
              "W145-LAB/evidence.json","W145-LAB/audit.py","W134-LAB/lifecycle134.py",
              "W134-LAB/nested.py","W114-LAB/lifecycle-audit.json"):
  result[path]=sha(r/path)
 x=json.loads((r/"W134-LAB/motion.json").read_text("utf-8"))
 y=json.loads((r/"W134-LAB/spi-regression.json").read_text("utf-8"))
 z=json.loads((r/"W135-LAB/native-differential.json").read_text("utf-8"))
 assert x["ordinary"]==576 and x["wake"]==64 and x["late"]==192 and len(x["nested"])==6
 assert y["accepted_motion_lifecycles"]==96 and y["foreground_irq_interleavings"]==36
 assert z["active_profile_apply_stubbed"] and z["profile_reset_not_tested"]
 return dict(prior_files_sha256=result,previous_ordinary_fifo=576,previous_wake=64,
             previous_late_end=192,previous_nested=6,previous_accepted_motion_lifecycle=96,
             previous_foreground_irq_interleavings=36,
             previous_profile_test_used_apply_stub=True,
             gap="Native ordinary teardown before runtime reinit, stock workqueue ownership, and capture-before-profile-transition.")

def check_paths(im,stock):
 spans={
 "shutdown_workqueue_create":(0xe06d4dc,0x2a),
 "shutdown_registered_handler":(0xe06d4b4,0x10),
 "ordered_shutdown_prefix":(SHUTDOWN,0x110),
 "stop_helper":(0xe06d984,0x50),
 "final_teardown":(0xe06d9e4,0x84),
 "spi_init":(0xe06d820,0x134),
 "spi_completion":(0xe06d7a0,0x64),
 "mode4_launch_selector":(0xe07efbc,0x98),
 "resume_thread_create":(0xe06d23c,0x42),
 "profile_command_thread_create":(0xe070c0c,0x44),
 "profile_command_worker":(0xe07249c,0xd8),
 "ordinary_profile_select":(0xe0721a0,0x3a),
 "ordinary_delayed_apply_schedule":(0xe070b80,0x34),
 "current_profile_selection_in_motion":(0xe072dca,0x24),
 }
 eq={k:im.get(a,n)==stock.get(a,n) for k,(a,n) in spans.items()}
 assert all(eq.values())
 prior=HERE.parent/"W131-LAB/W131-OFFLINE.hex"
 assert sha(prior)=="42302a191bd6f21c95392bf4e329b5c2655195cf1c17134c302ebe325900811f"
 assert im.get(0xe06dc34,0x96)==Image(prior).get(0xe06dc34,0x96)
 # Low-level launch previously optimized; lifecycle unchanged vs W131.
 assert im.u32(0xe06d4bc)==SHUTDOWN|1
 assert im.u32(0xe06d4c0)==0x2300a700
 assert im.u32(0xe070c54)==0xe07249d
 # Static verification only; these original routines are not changed.
 d=lambda p: instructions(im,p,4)[0][1:]
 assert d(0xe0721b8)==("strb","r3, [r4, #4]")
 assert d(0xe0721c0)==("bl","#0xe070b80")
 assert d(0xe06d56c)==("bl","#0xe06de10")
 assert d(0xe06d57c)==("bl","#0xe06d984")
 assert d(0xe06d588)==("msr","basepri, r4")
 assert d(0xe06d5a6)==("str","r5, [r4, #4]")
 assert d(0xe06d5e0)==("bl","#0xe06d9e4")
 return eq

def priorities(im):
 rows=[]
 for name,start,tcb,entry,priority in (
 ("shutdown workqueue",0xe06d4dc,0x2300a650,0xe07d879,5),
 ("resume worker",0xe06d23c,0x2300a5b0,0xe06d299,10),
 ("ordinary control worker",0xe070c0c,0x2300abe8,0xe07249d,10),
 ("motion worker",0xe07f244,0x2300b808,0xe07ef65,6),
 ("wheel/button worker",0xe06c174,0x2300a400,0xe06b18d,2)):
  with Arm(im,layout=S.LAYOUT) as m:
   seen=[]
   m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:seen.append((m.reg("r0"),m.reg("r3"),m.u32(m.reg("sp")+12))),
              begin=0xe07dbd0,end=0xe07dbd0)
   m.ends.add(0xe07dc04)
   m.run(start)
   assert seen==[(tcb,entry,priority)] and m.byte(tcb+14)==priority and m.byte(tcb+15)==0
   rows.append([name,priority,0])
 return rows

def prepare(m,im,wireless):
 setup(m,init=True)
 # Existing native fixture: real queue and mode-4 descriptor. Only physical
 # sensor/GPIO/IRQ services are modeled; no physical hardware exists here.
 for p in (0xe075858,0xe075398,0xe07d750,0xe087d88,0xe075800,0xe084e36):
  m.stub(p,value=0)
 w.configure(m,int(wireless),0,8)
 install(m,im,0xe0728c4)
 m.stubs.pop(0xe07f190,None)
 m.ends.add(0xe07f1f4);m.run(0xe07f190,0xe089fa7);m.ends.remove(0xe07f1f4)
 m.ends.add(0xe07f216);m.run(0xe07f212);m.ends.remove(0xe07f216)
 assert m.run(0xe06d820)==1
 assert m.u32(CONF+4)==DESC and m.u32(q.CALLBACK)==NATIVE_CB|1
 m.uc.mem_write(0x2300f382,b"\1");m.uc.mem_write(0x2300f377,b"\xb7\0")
 m.uc.mem_write(0x2300f375,b"\0")
 for p in (0x2300df78,0x2300df80,0x2300df64):m.put32(p,0)
 m.stub(0xe06ffc8,value=int(wireless))
 assert not size(m) and not m.byte(BUSY)
 return m

def start(m,rate):
 # Original timer selector sees native descriptor and ordinary configured
 # divisor fixture. It launches original normal motion acquisition.
 m.uc.mem_write(REPORT_DIV,bytes([rate]));m.uc.mem_write(REPORT_COUNT,bytes([rate-1]))
 m.uc.mem_write(0x2300f377,b"\xb7\0")
 m.run(REPORT)
 assert m.byte(BUSY)==1 and m.u32(COMPLETE)==0

def finish(m,data):
 m.uc.mem_write(rx,b"\0"+data)
 m.put32(spi+0x108,1)
 m.run(0xe06d7a0)
 assert not m.byte(BUSY) and not m.u32(spi+0x108)

def reapply(m):
 # Original mode-4 reapply plus original queue purge and W134 token reset.
 # Returned sensor status is modeled using the existing W134 fixture.
 m.stubs.pop(0xe07f7e8,None)
 def sensor_read(c):
  c.uc.mem_write(c.reg("r1"),bytes([0xb7 if c.reg("r0")==0x15 else 0]));return 1
 m.stub(S.READ,effect=sensor_read);m.stub(S.WRITE,value=1);m.stub(0xe06e6e0,value=0)
 assert m.run(0xe06d820)==1
 assert m.run(RESET,4)==1 and m.u32(CONF+4)==DESC
 assert not size(m) and not m.byte(q.SAMPLE)
 assert not m.byte(REPORT_DIV) and not m.byte(REPORT_COUNT)
 assert not m.byte(BUSY)

def teardown(m,im,wireless,selector,stopped):
 # Execute original shutdown dispatcher through native descriptor clear and
 # final ordinary SPI teardown, but stop before the later platform power
 # path. External low-level services and STOP result are virtual.
 for p in (0xe0708a8,0xe080404,0xe06dee8,0xe06de10,0xe0803e6,0xe069a70,
           0xe06c630,0xe06c6f0,0xe06d210,0xe06d1d8,0xe06abe8,0xe06ab78,
           0xe088820,0xe06c52c,0xe074590):
  m.stub(p,value=0)
 for off in (0x2f,0x33):
  p=im.u32(DESC+off)&~1
  if p:m.stub(p,value=0)
 m.uc.mem_write(im.u32(0xe06d65c),bytes([selector]))
 delays=[]
 def observed_stop(c):
  delays.append(1)
  if stopped:c.put32(spi+0x104,1)
  return 0
 m.stub(0xe084e36,effect=observed_stop)
 events=[]
 m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:events.append((p,m.byte(BUSY),size(m),m.u32(CONF+4))),
            begin=0xe06d57c,end=0xe06d5e4)
 m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:events.append((p,m.byte(BUSY),size(m),m.u32(CONF+4))),
            begin=0xe06d9e4,end=0xe06d9e4)
 m.ends.add(SHUTDOWN_END)
 m.run(SHUTDOWN)
 assert m.reg("pc")==SHUTDOWN_END and not m.u32(CONF+4)
 assert not m.byte(BUSY) and not m.u32(READY)
 m.ends.remove(SHUTDOWN_END)
 addresses=[r[0]for r in events]
 assert addresses.index(0xe06d57c)<addresses.index(0xe06d588)<addresses.index(0xe06d9e4)
 return len(delays),next(r[1]for r in events if r[0]==0xe06d588)

def lifecycle(im):
 rows=[]
 for wireless,selector,stopped,state in itertools.product((False,True),(0,1),(False,True),
                                                           ("idle","active","queued")):
  with Arm(im,layout=S.LAYOUT)as m:
   prepare(m,im,wireless)
   callbacks=[]
   m.stub(NATIVE_CB,effect=lambda c:callbacks.append(bytes(c.uc.mem_read(c.reg("r0"),6))) or 0)
   if state!="idle":start(m,8)
   if state=="queued":finish(m,OLD_DATA)
   assert size(m)==int(state=="queued") and not callbacks
   delays,busy_first=teardown(m,im,wireless,selector,stopped)
   assert busy_first==int(state=="active")
   assert size(m)==int(state=="queued")
   # A synthetic old END notification after final teardown must not use
   # a cleared mode descriptor or publish another sample.
   finish(m,OLD_DATA)
   assert size(m)==int(state=="queued") and not callbacks
   if state=="queued":
    # Shutdown workqueue priority 5 CAN precede motion's priority 6.
    # Runtime resume priority 10 cannot preempt a ready motion worker.
    # Run the normal worker here; not a forced impossible reset ordering.
    m.run(q.THREAD)
    assert callbacks==[q.decode(OLD_DATA)] and not size(m)
   reapply(m)
   start(m,8);finish(m,FRESH_DATA)
   assert size(m)==1
   m.run(q.THREAD)
   assert callbacks==([q.decode(OLD_DATA)] if state=="queued" else [])+[q.decode(FRESH_DATA)]
   assert not size(m)
   rows.append(dict(transport_fixture="wireless" if wireless else "wired",
     shutdown_stock_branch_fixture=selector,virtual_stop_event=stopped,
     original_input_state=state,stop_delay_stub_calls=delays,
     busy_after_first_stop=busy_first,busy_after_final_teardown=0,
     queue_preserved_by_shutdown=state=="queued",
     stale_end_after_final_teardown_added_sample=False,
     old_queued_callback_before_runtime_resume=state=="queued",
     fresh_first_sample_delivered=True,
     no_timing_or_transport_claim=True))
 return rows

def profile_boundary(im):
 rows=[]
 for wireless,destination,case in itertools.product((False,True),(1,2,3),
                    ("complete_before_switch","complete_after_switch","start_after_switch")):
  with Arm(im,layout=S.LAYOUT)as m:
   prepare(m,im,wireless)
   m.uc.mem_write(M.SETTINGS+4,b"\0")
   scheduled=[]
   m.stub(M.SCHEDULE_SAVE,value=0)
   # Run the native profile delayed-work submission to its ordinary
   # scheduler boundary. Do not execute real flash persistence/application.
   m.stub(0xe07db68,effect=lambda c:scheduled.append((c.reg("r2"),c.reg("r3"))) or 1)
   def call(group,command,payload=(),length=None):
    # Only original normal profile controls already verified by W135.
    p=bytearray(64);p[0]=0xa0;p[2]=2
    p[3:6]=bytes([len(payload) if length is None else length,group,command])
    p[6:6+len(payload)]=bytes(payload)
    m.uc.mem_write(M.PACKET,bytes(p));m.run(M.GROUP1 if group else 0xe071fe8)
    r=bytes(m.uc.mem_read(M.PACKET,64));assert r[0]==0xa0
    return r[6:6+r[3]]
   # Test ordinary inactive-profile angle selection through the native
   # documented control, not an invented property or sensor setting.
   if destination!=1:
    assert call(1,20,(destination,15))==bytes([destination,15])
    assert call(1,0x94,(destination,),2)==bytes([destination,15])
   sampled=[];selected=[]
   # Leave the genuine motion callback executing native code through
   # active-profile selection, then stop before unrelated motion math.
   m.stub(0xe068c0c,value=0)
   m.stub(0xe072c60,value=0)
   m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:sampled.append(bytes(m.uc.mem_read(m.reg("r0"),6))),
              begin=NATIVE_CB,end=NATIVE_CB)
   m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:selected.append(m.reg("r3")),
              begin=0xe072dd2,end=0xe072dd2)
   def observe_motion():
    m.ends.add(0xe072dd6)
    m.run(q.THREAD)
    assert m.reg("pc")==0xe072dd6 and not size(m)
    m.ends.remove(0xe072dd6)
   if case!="start_after_switch":start(m,8)
   if case=="complete_before_switch":
    finish(m,OLD_DATA);observe_motion()
   assert call(0,5,(destination,))==bytes([destination])
   assert call(0,0x85,(),1)==bytes([destination])
   if case=="start_after_switch":
    start(m,8);finish(m,FRESH_DATA);observe_motion()
   elif case=="complete_after_switch":
    assert m.byte(BUSY)==1 and size(m)==0
    finish(m,OLD_DATA);observe_motion()
   assert selected==[0 if case=="complete_before_switch" else destination-1],selected
   assert sampled==[q.decode(FRESH_DATA if case=="start_after_switch" else OLD_DATA)]
   assert len(scheduled)==int(destination!=1),scheduled
   rows.append(dict(transport_fixture="wireless" if wireless else "wired",
     changed_profile=destination!=1,destination_profile=destination,
     modeled_acquisition_order=case,profile_seen_by_native_motion_callback=selected[0]+1,
     sensor_data_preserved=True,delayed_apply_submitted=bool(scheduled),
     actual_apply_or_profile_transform_executed=False))
 return rows

def main():
 im,stock=pinned()
 report=dict(offline_only=True,physical_device_access=False,firmware_modified=False,
             actual_incidence_or_latency_measured=False,coverage=coverage(),
             stock_equal_paths=check_paths(im,stock),native_priority_creation=priorities(im),
             lifecycle=lifecycle(im),profile_transition=profile_boundary(im))
 assert len(report["lifecycle"])==24 and len(report["profile_transition"])==18
 report["conclusion"]=[
 "Original shutdown workqueue priority 5 can preempt motion priority 6. Resume and control priority 10 do not preempt a ready unlocked motion worker.",
 "Both modeled STOP outcomes leave busy unchanged during first stop if a transfer was active; the final original teardown clears it. A synthetic old END after final teardown creates no new sample.",
 "Shutdown alone preserves already queued motion; the normal higher-priority motion worker can consume an old record before lower-priority resume. A real transport report after shutdown is not verified.",
 "An ordinary profile selection changes active profile before deferred apply. An acquisition begun under the old selection and completed after the change is read by the native motion callback using the new selected profile. No actual hardware profile application or numeric transform is measured.",
 "The observed transition does not establish a bug without capture-time versus delivery-time profile semantics, real sensor completion timing and transport acceptance evidence. Do not modify firmware ownership policy or discard legitimate motion from these facts alone.",
 "No new firmware or release. Unknown late hardware completion after a fresh START, running callback blocked across resume, actual event priority and final transport lifecycle remain outside this audit."
 ]
 print(json.dumps(report,indent=2))
if __name__=="__main__":
 if not __debug__:raise RuntimeError("Assertions required; run without optimization.")
 main()

