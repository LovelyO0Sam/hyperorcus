"""W153 bounded-source retry reference and original native ownership blockers.
Only original ordinary source/driver code in virtual CPU and software RAM.
No executable firmware rewrite/output, physical controller/MMIO or devices.
Actual transport, descriptor allocator and physical controller setup callbacks
remain explicit external boundaries; native driver mutex/endpoint software
enqueue, normal class callbacks and source ownership are real instructions.
"""
from pathlib import Path
import sys,struct,json
HERE=Path(__file__).resolve().parent;R=HERE.parent
sys.path.insert(0,str(R/"W152-LAB"))
from audit152 import Arm,S,pinned,sha,setup_classes,ordinary_pending_after_failure,stable_snapshot,CTRL,CTRL_DATA,RAW_EVENT_Q,SOF_POST,SOF_DONE,DRIVER_THREAD,DEVICE,WATCH,depth,nodes,body,publish,worker,observe_calls
from audit151 import KERNEL,USB,USB_LIFECYCLE,GET,EQ,setup,MODE,Q,BUSY,DATA,FIRST,STABLE,CONNECTED,COMPLETE
from audit import UC_HOOK_CODE,instructions,WHEEL_MAP,w
from phase_usb_submit_lifecycle import ENQUEUE,ALLOC,DESCRIPTOR,API
from retry_contract import Snapshot,eligible
DT=0x2300afd8;MUTEX=CTRL_DATA+0x84;MLOCK=0xe07d55c;MUNLOCK=0xe07d64c
SOF_CB=0xe080596;INNER_ENQUEUE=0xe08326a
PINS={"W152-LAB/audit152.py":"4bfdbbce8e54f16e1b42847361277a177984a0256c98cc4309d8cec7c9d9d13e",
      "W152-LAB/evidence.json":"d4b56fadaedf3da7ddb3744c48e4f0a2dc7ced00aca9bf77b1b8c9a0df7b998b",
      "W151-LAB/audit151.py":"780611c2f41019e788235e61c65dcfca2b555df473460d2082af0c4cf9aa12b4",
      "W150-LAB/evidence.json":"1b3d80bdee86a78e1afb756e617b25c19cec2a42147e0f9251825ba14881a4fb"}
def current(m,tcb,prio):
 # Explicit virtual context fixture, never a physical scheduling/priority change.
 h=KERNEL+0x1c
 m.uc.mem_write(tcb+0xd,bytes([0x80,prio&255,0]))
 m.put32(tcb,h);m.put32(tcb+4,h);m.put32(h,tcb);m.put32(h+4,tcb)
 m.put32(KERNEL+8,tcb);m.put32(KERNEL+0x18,tcb);m.setreg("basepri",0)
def native_driver_init_thread(image):
 with Arm(image,layout=S.LAYOUT)as m:
  seen=[]
  m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:seen.append((m.reg("r0"),m.reg("r3"),m.u32(m.reg("sp")+0xc))),begin=0xe07dbd0,end=0xe07dbd0)
  m.ends.add(0xe07dc04);m.run(0xe077470)
  assert seen==[(DT,DRIVER_THREAD|1,0xfffffff8)] and m.byte(DT+0xe)==0xf8 and m.byte(DT+0xf)==0 and m.byte(DT+0xd)==4
  return dict(priority=-8,original_declared_stack_bytes=1024,initial_scheduler_lock=0,same_normal_driver_entry=True)
def actual_waiter(m):
 assert nodes(m)==[]
 m.uc.mem_write(USB,bytes(200));current(m,USB,9)
 m.stub(0xe07e528,value=0)
 # Execute existing normal K_FOREVER queue-get's real wait-list insertion.
 # Stop before context-switch helper. No native scheduler/system write.
 m.ends.add(0xe07dfa2);m.run(GET,EQ,0,0xffffffff,0xffffffff);m.ends.remove(0xe07dfa2)
 assert m.reg("basepri")==0x60 and m.byte(USB+0xd)==2 and m.u32(USB+8)==EQ+8
 assert m.u32(EQ+8)==m.u32(EQ+12)==USB and m.u32(USB)==m.u32(USB+4)==EQ+8
 # Model the known driver worker being selected now. No actual context switch.
 current(m,DT,-8)
def driver_software_setup(m,f,image,speed):
 # Preserve actual original class software registrations.
 chain=setup_classes(m,speed)
 m.stubs.pop(MLOCK);m.stubs.pop(MUNLOCK)
 # Original controller software state + endpoint table init. Stop BEFORE
 # driver's physical initialization callback; no MMIO pages mapped.
 m.ends.add(0xe083436);m.run(0xe0832aa,CTRL);m.ends.remove(0xe083436)
 assert m.u32(MUTEX)==m.u32(MUTEX+4)==MUTEX and m.u32(MUTEX+8)==m.u32(MUTEX+0xc)==0
 m.uc.mem_write(DT,bytes(200));current(m,DT,-8)
 api=m.u32(CTRL+8)
 # Explicit physical startup/enable boundaries, original software wrapper
 # and controller mutex execute normally.
 for off in (0x34,0x2c,0x18):m.stub(m.u32(api+off)&~1,value=0)
 assert m.run(0xe082d1c,CTRL,SOF_POST|1,DEVICE)==0
 assert m.run(0xe082c8a,CTRL)==0
 # Ordinary original HID endpoint 0x81, interrupt, 8B, interval1 fixture.
 m.uc.mem_write(S.LAYOUT.stack,b"\1\0\0\0")
 assert m.run(0xe082a30,CTRL,0x81,3,8)==0
 ep=m.u32(CTRL_DATA+0x44)
 assert ep==0x2300d620 and m.byte(ep+0x18)==0x81 and m.byte(ep+0x14)&1
 assert m.u32(CTRL_DATA+0xa0)&3==3
 # Native endpoint enqueue is pure original queue/event flag software; let
 # it execute too. No controller service/peripheral transfer is executed.
 assert ENQUEUE in m.stubs;m.stubs.pop(ENQUEUE)
 return ep,chain
def snap(m,ep,epoch):
 waitq=EQ+8
 waiting=(m.u32(EQ)==m.u32(EQ+4)==0 and m.u32(waitq)==m.u32(waitq+4)==USB and
          m.byte(USB+0xd)==2 and m.u32(USB+8)==waitq and m.u32(USB)==m.u32(USB+4)==waitq)
 return Snapshot(has_report=bool(depth(m)),busy=bool(m.u32(BUSY)),
  driver_thread=m.u32(KERNEL+8)==DT and m.byte(DT+0xe)==0xf8 and m.reg("ipsr")==0,
  wired_ready=m.byte(0x2300e70d)==1 and m.byte(MODE)==2 and m.byte(CONNECTED)==1,
  source_waiter=waiting,
  driver_ready=m.u32(CTRL_DATA+0xa0)&3==3 and bool(m.byte(ep+0x14)&1),
  driver_software_empty=m.u32(ep)==m.u32(ep+4)==m.u32(DEVICE+0x20)==m.u32(DEVICE+0x24)==0,
  verified_failure_epoch=epoch)
def child_call(m,sp,entry,*args):
 m.setreg("sp",sp);m.setreg("lr",m.stop|1)
 for i,v in enumerate(args):m.setreg("r"+str(i),v)
 m.uc.emu_start(entry|1,m.stop,count=20000)
 assert m.reg("pc")==m.stop,hex(m.reg("pc"))
 return m.reg("r0")
def sof_reference(m,ep,epoch):
 # Actual original raw type-5 software event and class-list traversal.
 assert m.u32(RAW_EVENT_Q+0x20)==0 and m.u32(DEVICE+0x20)==0
 m.uc.mem_write(DATA,bytes([5,0,0,0])+struct.pack("<II",0,CTRL))
 assert m.run(SOF_POST,CTRL,DATA)==0 and m.u32(RAW_EVENT_Q+0x20)==1
 m.ends.update((SOF_CB,SOF_DONE));m.run(DRIVER_THREAD);assert m.reg("pc")==SOF_CB
 m.ends.remove(SOF_CB);ctx=m.uc.context_save();sp=m.reg("sp")
 decision=eligible(snap(m,ep,epoch));count=0;tryret=None;stack_low=[]
 tracker=m.uc.hook_add(UC_HOOK_CODE,lambda u,p,n,_:stack_low.append(m.reg("sp")))
 try:
  if decision=="would_try_once":
   # Original ordinary controller mutex nonblocking acquisition, not new lock
   # or IRQ mask. Refuse if already owned by current thread (unexpected
   # nesting); other-owner contention is actual K_NO_WAIT return.
   if m.u32(MUTEX+8)==DT:decision="already_owned"
   else:
    tryret=child_call(m,sp,MLOCK,MUTEX,0,0,0)
    if tryret:
     assert tryret==0xfffffff0;decision="mutex_contended"
    else:
     assert m.u32(MUTEX+8)==DT and m.u32(MUTEX+0xc)==1
     if eligible(snap(m,ep,epoch))=="would_try_once":
      child_call(m,sp,FIRST);count=1;decision="attempted_once"
     else:decision="recheck_refused"
     assert m.u32(MUTEX+8)==DT and m.u32(MUTEX+0xc)==1
     assert child_call(m,sp,MUNLOCK,MUTEX)==0 and m.u32(MUTEX+0xc)==0
 finally:
  m.uc.hook_del(tracker);m.uc.context_restore(ctx)
 assert count in (0,1)
 m.uc.emu_start(SOF_CB|1,m.stop,count=20000)
 assert m.reg("pc")==SOF_DONE and m.reg("basepri")==0;m.ends.remove(SOF_DONE)
 assert m.u32(RAW_EVENT_Q+0x20)==0
 return dict(decision=decision,attempt_count=count,trylock_return=tryret,
   parent_stack_bytes_at_callback=S.LAYOUT.stack-sp,deepest_nested_virtual_stack_bytes=sp-min(stack_low)if stack_low else 0)
def complete_accepted(m,f,ep):
 # Only deliver a simulated success completion for a descriptor genuinely
 # accepted into the native software endpoint queue. Physical send/cancel
 # and buffer allocator are still external bounded fixtures.
 assert m.u32(ep)==DESCRIPTOR and m.u32(ep+4)==DESCRIPTOR and m.u32(BUSY)==1
 assert m.run(0xe08289e,ep)==DESCRIPTOR and m.u32(ep)==m.u32(ep+4)==0
 data=bytes(m.uc.mem_read(STABLE,8));f.pending.append((DESCRIPTOR,data));f.consume()
 return data

def positive_and_failures(image):
 rows=[]
 for speed in (0,1):
  for initial in ("allocfail","enqueuefail"):
   with Arm(image,layout=S.LAYOUT)as m:
    f,b=ordinary_pending_after_failure(m,initial);ep,chain=driver_software_setup(m,f,image,speed);actual_waiter(m)
    assert eligible(snap(m,ep,True))=="would_try_once"
    lock_trace=observe_calls(m,(MLOCK,MUNLOCK,INNER_ENQUEUE,0xe07df70,FIRST))
    low=[]
    m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:low.append((m.u32(MUTEX+8),m.u32(MUTEX+0xc),m.byte(DT+0xf))),begin=INNER_ENQUEUE,end=INNER_ENQUEUE)
    source_before=bytes(m.uc.mem_read(EQ,16));f.result="allocfail"
    # A failed attempt retains head, releases mutex; do not spin.
    a=sof_reference(m,ep,True)
    assert a["attempt_count"]==1 and depth(m)==1 and m.u32(BUSY)==0 and m.u32(ep)==0 and not low
    f.result="ok";bcase=sof_reference(m,ep,True)
    assert bcase["attempt_count"]==1 and depth(m)==1 and m.u32(BUSY)==1 and m.u32(ep)==DESCRIPTOR
    assert low==[(DT,2,255)] and m.byte(DT+0xf)==0
    assert bytes(m.uc.mem_read(EQ,16))==source_before
    busy=sof_reference(m,ep,True);assert busy["decision"]=="busy"and not busy["attempt_count"] and len(low)==1
    assert complete_accepted(m,f,ep)==b and depth(m)==0 and m.u32(BUSY)==0
    empty=sof_reference(m,ep,True);assert empty["decision"]=="empty"and not empty["attempt_count"]
    assert not[x for x in lock_trace if x[0]==0xe07df70] # no known mutex wait
    assert len([x for x in lock_trace if x[0]==FIRST])==2
    assert m.u32(MUTEX+8)==m.u32(MUTEX+0xc)==0
    rows.append(dict(speed_fixture=speed,initial_driver_error=initial,allocation_failure_attempt=a,
       later_ready_attempt=bcase,busy_skip=busy,empty_skip=empty,
       original_recursion_depth_on_software_enqueue=2,no_wait_scheduler_entry=True,
       recognized_reference_epoch_only=True,actual_endpoint_software_queue_accepted_once=True,
       measured_physical_transfer=False))
 return rows

def negatives(image):
 rows=[]
 for why in ("unknown_epoch","active_owner","other_mutex_owner","same_mutex_owner","stopped_mode","driver_stopped"):
  with Arm(image,layout=S.LAYOUT)as m:
   f,b=ordinary_pending_after_failure(m,"allocfail");ep,_=driver_software_setup(m,f,image,1)
   if why!="active_owner":actual_waiter(m)
   if why=="other_mutex_owner":
    # Actual ordinary native lock acquisition by other modeled thread.
    # Supply a contended state, then explicit virtual driver context.
    m.uc.mem_write(USB_LIFECYCLE,bytes(200));current(m,USB_LIFECYCLE,-16)
    assert m.run(MLOCK,MUTEX,0,0,0)==0;current(m,DT,-8)
   if why=="same_mutex_owner":assert m.run(MLOCK,MUTEX,0,0,0)==0
   if why=="stopped_mode":f.lifecycle(1);assert m.byte(MODE)==0
   if why=="driver_stopped":
    # Explicit ordinary controller software disabled state fixture from its known
    # bit1 gate. Not a physical stop or real controller register write.
    m.put32(CTRL_DATA+0xa0,m.u32(CTRL_DATA+0xa0)&~2)
   before=stable_snapshot(m);locks=bytes(m.uc.mem_read(MUTEX,20));calls=observe_calls(m,(FIRST,INNER_ENQUEUE,0xe07df70))
   res=sof_reference(m,ep,why!="unknown_epoch")
   expected={"unknown_epoch":"identity_epoch_unknown","active_owner":"owner_active","other_mutex_owner":"mutex_contended",
             "same_mutex_owner":"already_owned","stopped_mode":"mode","driver_stopped":"driver_not_ready"}[why]
   assert res["decision"]==expected and not res["attempt_count"] and before==stable_snapshot(m)
   assert locks==bytes(m.uc.mem_read(MUTEX,20)) and not calls and m.u32(ep)==0
   if why=="other_mutex_owner":assert res["trylock_return"]==0xfffffff0;current(m,USB_LIFECYCLE,-16);assert m.run(MUNLOCK,MUTEX)==0
   if why=="same_mutex_owner":assert m.run(MUNLOCK,MUTEX)==0
   rows.append(dict(case=why,result=res,no_ordinary_submit_or_scheduler_wait=True))
 return rows


def detach_reconnect_indistinguishable(image):
 from dataclasses import replace
 with Arm(image,layout=S.LAYOUT)as m:
  f,b=ordinary_pending_after_failure(m,"allocfail");ep,_=driver_software_setup(m,f,image,1);actual_waiter(m)
  old=snap(m,ep,True);assert eligible(old)=="would_try_once"
  snapshots=[]
  # Existing application lifecycle events. Driver disable/enable is the
  # already established external fixture, native ordinary state is real.
  for ev in (1,0,5):
   f.lifecycle(ev);snapshots.append([m.byte(MODE),m.byte(CONNECTED),m.u32(BUSY),depth(m),m.byte(USB+0xd)])
  assert snapshots==[[0,0,0,1,2],[1,1,0,1,2],[2,1,0,1,2]]
  new=snap(m,ep,False)
  assert replace(new,verified_failure_epoch=True)==old
  before=stable_snapshot(m);r=sof_reference(m,ep,False)
  assert r["decision"]=="identity_epoch_unknown" and not r["attempt_count"] and stable_snapshot(m)==before
  return dict(application_events=[1,0,5],state_mode_connected_busy_ring_waiter=snapshots,
   all_known_reference_software_gates_match_initial_failure=True,verified_epoch_external_only=True,
   refuse_after_transition=True,device_cancel_delivery_unmeasured=True)

def unguarded_preemption_counterexample(image):
 # An unguarded new SOF FIRST call while original consumer is between its
 # successful busy=0 test and staging old head. Supply real normal descriptor
 # allocation and completion boundaries in an interleaving fixture.
 with Arm(image,layout=S.LAYOUT)as m:
  f,b=ordinary_pending_after_failure(m,"allocfail")
  m.ends.add(0xe06e0ee);m.run(FIRST);m.ends.remove(0xe06e0ee)
  assert m.reg("basepri")==0 and m.u32(BUSY)==0 and depth(m)==1
  saved=m.uc.context_save();old_sp=m.reg("sp")
  alt=S.LAYOUT.stack-0x8000
  child_call(m,alt,FIRST)
  assert f.pending[0][1]==b and m.u32(BUSY)==1
  p,data=f.pending.pop();assert p==DESCRIPTOR and data==b
  # Transport completion supplied after the first original accepted report.
  # Do not invoke fixture.consume stack-overwrite on the paused outer stack.
  child_call(m,alt,COMPLETE);assert depth(m)==0 and m.u32(BUSY)==0 and not f.pending
  m.uc.context_restore(saved);m.uc.emu_start(0xe06e0ee|1,m.stop,count=20000)
  assert m.reg("pc")==m.stop and f.pending[0][1]==b and depth(m)==0 and m.u32(BUSY)==1
  f.consume();assert depth(m)==0 and not f.pending
  return dict(unguarded_retry_can_duplicate_stale_head=True,accepted_payloads=[b.hex(),b.hex()],
              ordinary_source_owner_active_not_waiting=True,physical_interleave_timing_not_measured=True)

def direct_button_owner(image):
 rows=[]
 for order in ("button_then_completion","button_then_motion_before_completion","button_then_two_motion_before_completion","motion_then_button"):
  with Arm(image,layout=S.LAYOUT)as m:
   f=setup(m,True,result="ok");w.configure(m,0,0,1);m.put32(0x2300d3a8,0);m.put32(0x2300d2cc,0)
   # Existing normal mapping fixture from W139, no fake USB submission.
   for p in (0xe068c0c,0xe06a0a4,0xe06a0dc,0xe075858,0xe075398,0xe0692dc,0xe06c2c8,0xe06d678,0xe06ffc8,0xe088848,0xe06bfb4):m.stub(p,value=0)
   for p,v in ((0x2300e70d,1),(MODE,2),(0x2300e711,0),(0x2300e2ac,0),(0x2300e1bb,1)):m.uc.mem_write(p,bytes([v]))
   m.run(0xe0855fc,0x2300ba74,0x2300ba9c,10,8)
   seen=[]
   def button():
    m.uc.mem_write(0x23022500,bytes([1,0,0,0,0]));m.run(WHEEL_MAP,1,1,1,0x23022500)
   def motion():
    assert publish(m,body(1))==1;worker(m)
   def finish():
    assert f.pending;seen.append(f.pending[0][1]);f.consume()
   if order=="motion_then_button":
    motion();assert depth(m)==1 and f.pending[0][1]==body(1);button()
    # Original nonempty ring selects ordinary button-state message.
    assert len(nodes(m))==1;worker(m);assert depth(m)==1
    finish();assert seen[0]==body(1)
   else:
    button();assert depth(m)==0 and f.pending[0][1]==body(0,x=0,y=0,button=1)
    if order=="button_then_completion":finish();motion();assert depth(m)==1
    else:
     motion();assert depth(m)==1 and f.pending[0][1]==body(0,x=0,y=0,button=1)
     if order=="button_then_two_motion_before_completion":
      assert publish(m,body(-2,x=-7,y=9))==1;worker(m);assert depth(m)==2
      finish();assert depth(m)==1 and f.pending
     else:
      finish();assert depth(m)==0 and not f.pending
   while f.pending:finish()
   wheel_sum=sum(struct.unpack_from("<b",p,1)[0]for p in seen)
   x_sum=sum(struct.unpack_from("<h",p,2)[0]for p in seen)
   expect_drop=order in ("button_then_motion_before_completion","button_then_two_motion_before_completion")
   if order=="button_then_two_motion_before_completion":
    assert wheel_sum==-2 and x_sum==-7
   else:assert wheel_sum==(0 if expect_drop else 1) and x_sum==(0 if expect_drop else 5)
   rows.append(dict(order=order,actual_driver_boundary_reports=[p.hex()for p in seen],
       source_motion_message_was_accepted=True,expected_wheel_xy=[-1,-2,6] if order=="button_then_two_motion_before_completion"else [1,5,-3],
       simulated_completed_wheel_xy=[wheel_sum,x_sum,sum(struct.unpack_from("<h",p,4)[0]for p in seen)],
       ordinary_completion_unconditionally_popped_other_head=expect_drop,
       conditional_software_ordering_not_physical_reachability_measurement=True))
 return rows
def main():
 for p,h in PINS.items():assert sha(R/p)==h,p
 im,stock=pinned()
 ranges=((FIRST,0x2c),(0xe06ea84,0x54),(MLOCK,0xf0),(MUNLOCK,0x90),(0xe082bac,0x50),
         (0xe083034,0x1c),(0xe083162,0x12),(INNER_ENQUEUE,0x40))
 assert all(im.get(a,n)==stock.get(a,n)for a,n in ranges)
 out=dict(no_device_access=True,firmware_modified=False,source_reference_deployable=False)
 for name,img in (("stock",stock),("W134",im)):
  out[name]=dict(registered_driver_thread=native_driver_init_thread(img),
       controlled_epoch_trylock_retry=positive_and_failures(img),gates=negatives(img),
       cross_epoch_gate_indistinguishable=detach_reconnect_indistinguishable(img),unguarded_active_consumer_interleave=unguarded_preemption_counterexample(img),normal_direct_button_owner=direct_button_owner(img))
 assert out["stock"]==out["W134"]
 out["conclusion"]=["Native USB SOF driver thread priority -8; source consumer priority9; driver native enqueue lock has K_FOREVER path with recursive ownership.",
  "Reference-only same-epoch waiting-owner + no-wait pre-acquire permits native endpoint software enqueue once per event under supplied bounded conditions.",
  "Busy/empty/mode/active-owner/contended-lock/unknown-epoch defer; no extra normal submit (constant guard would still cost cycles).",
  "Unguarded SOF FIRST can duplicate stale paused source snapshot given ordinary accepted-completion interleave.",
  "Original direct button report completion can pop unrelated newly queued motion head. Busy is not descriptor-to-head identity; W134 same.",
  "Actual old completion/cancellation identity and verified failure epoch absent; physical driver and full stack bound unmeasured. Do NOT integrate retry or W150; no executable firmware."]
 print(json.dumps(out,indent=2))
if __name__=="__main__":main()



