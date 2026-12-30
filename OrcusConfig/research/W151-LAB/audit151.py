"""W151 original ordinary USB message ownership, allocator, wake and resume audit.
All code is read-only with virtual CPU/RAM. Native original heap init and
allocator use only the original mapped virtual memory. No executable image
changes; no hardware, MMIO, devices or new firmware. Actual USB driver and
scheduler/context boundaries remain explicit fixtures.
"""
from pathlib import Path
import sys,struct,json
HERE=Path(__file__).resolve().parent;R=HERE.parent
sys.path.insert(0,str(R/"W150-LAB"))
from audit150 import Arm,S,pinned,depth,body,sha,ENTRY,DATA,FIRST,Q,BUSY,STABLE,COMPLETE,MODE,CONNECTED
from audit149 import Fixture
from audit import KERNEL,MOTION_TCB,UC_HOOK_CODE
from ORCUS import mouse as M
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
EQ=0x230093cc;HEAP=0x23009264;USB=0x2300a760;USB_LIFECYCLE=0x2300ac78
GET=0xe07d6ec;PEEK=0xe0857fa;FREE=0xe085e8c;ALLOC=0xe07ea68;SRC=0xe06df88
LOOP_END=0x23002cfe;WAIT_ENTRY=0xe07df70;SUSPEND=0xe06dee8;RESUME=0xe06defc
PINS={"W150-LAB/audit150.py":"075b65c630029a04efba9a91756ed23fbd36e2610b23312e781eb5dca6b5e769",
"W150-LAB/evidence.json":"1b3d80bdee86a78e1afb756e617b25c19cec2a42147e0f9251825ba14881a4fb",
"W149-LAB/evidence.json":"4f250b7cc23fea5785c41cb85c61f1f71aaad44ac729aa2d438822ec8a3e5066",
"W146-LAB/check146.py":"0e123bb2b67525dc47d0a3ef1a1e11012a434e4a20c331fa73ff73de4d1be691"}
def nodes(m):
 p=m.u32(EQ);tail=m.u32(EQ+4);result=[]
 while p:
  assert p%4==0 and p not in result and len(result)<300
  assert m.u32(p-4)==HEAP
  result.append(p);p=m.u32(p)
 assert tail==(result[-1]if result else 0)
 return result
def setup(m,driver_fixture=False,result="ok",start=0):
 assert m.u32(HEAP)==0 and m.u32(HEAP+4)==0x2301b9e0 and m.u32(HEAP+8)==8192
 assert bytes(m.uc.mem_read(EQ,16))==struct.pack("<IIII",0,0,EQ+8,EQ+8)
 # Run actual original ordinary heap initializer, not a fabricated free list.
 assert m.run(0xe07d2e8)==0 and m.u32(HEAP)==0x2301b9e0
 m.run(0xe08048a) # ordinary report ring init, no device
 f=None
 if driver_fixture:f=Fixture(m);f.reset(0,0,2,start,1,result=result)
 else:m.uc.mem_write(MODE,b"\2")
 m.uc.mem_write(0x2300e70d,b"\1");m.put32(0x2300bb8c,0);m.uc.mem_write(M.TICKS,b"\x08")
 return f
def publish(m,b):
 m.uc.mem_write(DATA,b)
 ret=m.run(SRC,3,DATA,len(b));assert m.reg("basepri")==0
 return ret
def payload(m,p):return bytes(m.uc.mem_read(p+6,m.byte(p+4)))
def get(m):
 ret=m.run(GET,EQ,0,0,0);assert m.reg("basepri")==0
 return ret
def free(m,p):
 assert p and m.u32(p-4)==HEAP and p not in nodes(m)
 m.run(FREE,p);assert m.reg("basepri")==0
def worker(m):
 m.ends.add(LOOP_END);m.run(ENTRY);m.ends.remove(LOOP_END)
 assert m.reg("pc")==LOOP_END and m.reg("basepri")==0
def scheduler_fixture(m,waiting):
 # Model valid ordinary ready/wait list while motion worker priority6 is
 # current and USB worker priority9 is not current. No real context switch.
 h=KERNEL+0x1c
 for t,p,s in ((MOTION_TCB,6,0x80),(USB,9,2 if waiting else 0x80),(USB_LIFECYCLE,9,4)):
  m.uc.mem_write(t,bytes(200));m.uc.mem_write(t+0xd,bytes([s,p,0]))
 m.put32(h,MOTION_TCB);m.put32(h+4,MOTION_TCB if waiting else USB)
 m.put32(MOTION_TCB,h if waiting else USB);m.put32(MOTION_TCB+4,h)
 m.put32(KERNEL+8,MOTION_TCB);m.put32(KERNEL+0x18,MOTION_TCB)
 if waiting:
  assert not nodes(m);m.put32(EQ+8,USB);m.put32(EQ+12,USB);m.put32(USB,EQ+8);m.put32(USB+4,EQ+8)
 else:
  m.put32(USB,h);m.put32(USB+4,MOTION_TCB)
 m.stub(0xe07e528,value=0);m.stub(0xe085c28,value=0)
 return h
def observe_calls(m,addrs):
 calls=[]
 for a in addrs:m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:calls.append((p,m.reg("r0"),m.reg("r1"),m.reg("r2"))),begin=a,end=a)
 return calls

def native_heap_fifo(image):
 with Arm(image,layout=S.LAYOUT)as m:
  setup(m);calls=observe_calls(m,(0xe085e5c,0xe080848,0xe07ea88,FREE,0xe0807d8))
  expected=[];addresses=[]
  # Bound the replay. Natural allocator failure is required before end.
  for i in range(300):
   data=body(i%255-127,x=i,y=-i)
   old=(m.u32(EQ),m.u32(EQ+4))
   if not publish(m,data):
    assert (m.u32(EQ),m.u32(EQ+4))==old;break
   p=m.u32(EQ+4);assert m.u32(p-4)==HEAP and m.byte(p+4)==8 and m.byte(p+5)==3
   assert p not in addresses;addresses.append(p);expected.append(data)
  else:raise AssertionError("no bounded allocator failure")
  assert len(addresses)==254 and nodes(m)==addresses and all(payload(m,p)==b for p,b in zip(addresses,expected))
  assert all(t[1]==HEAP and t[3]==24 for t in calls if t[0]==0xe085e5c)
  raw_alloc=[t for t in calls if t[0]==0xe080848]
  assert len(raw_alloc)==255 and all(t[1]==HEAP and t[3]==28 for t in raw_alloc)
  assert not [t for t in calls if t[0]==0xe07ea88] # actual normal intrusive append: no wrapper allocation
  # Peek is the actual existing native helper, non-destructive. It does not
  # invent a new reservation or completion event.
  before=bytes(m.uc.mem_read(EQ,16))
  assert m.run(PEEK,EQ)==m.run(PEEK,EQ)==addresses[0] and bytes(m.uc.mem_read(EQ,16))==before
  retained=get(m);assert retained==addresses[0] and nodes(m)==addresses[1:]
  assert publish(m,body(1))==0 # still owns an allocated block despite dequeuing
  free(m,retained)
  assert publish(m,body(2))==1
  reused=m.u32(EQ+4);assert reused==retained and payload(m,reused)==body(2)
  expected_after=addresses[1:]+[reused]
  # A freed/reused pointer alone cannot identify a message/generation.
  for p in expected_after:
   assert m.run(PEEK,EQ)==p and get(m)==p;free(m,p)
  assert get(m)==m.run(PEEK,EQ)==0 and nodes(m)==[]
  freed=[t for t in calls if t[0]==FREE]
  inner=[t for t in calls if t[0]==0xe0807d8]
  assert [t[1]for t in freed]==[retained]+expected_after
  assert [(t[1],t[2])for t in inner]==[(HEAP,p-4)for p in [retained]+expected_after]
  # Refill exact native allocator after all owned messages released once.
  second=[]
  for i in range(300):
   if not publish(m,body(1,x=i)):break
   second.append(m.u32(EQ+4))
  assert len(second)==254 and set(second)==set(addresses)
  for p in second:assert get(m)==p;free(m,p)
  assert nodes(m)==[] and get(m)==0 and m.reg("basepri")==0
  return dict(original_shared_heap_bytes=8192,isolated_initial_message_capacity=254,
   ordinary_alloc_failure_at=255,user_message_allocation_bytes=24,raw_allocator_requested_bytes=28,
   intrusive_append_wrapper_allocations=0,held_message_uses_allocator_slot=True,
   after_release_new_message_reused_same_address=True,peek_does_not_unlink=True,
   native_fifo_order_verified=True,exact_release_pointer_and_heap_verified=True,isolated_refill_capacity=254,
   not_live_available_headroom_or_dedicated_queue_limit=True)

def peek_append(image):
 with Arm(image,layout=S.LAYOUT)as m:
  setup(m)
  vals=[body(-127,x=32767),body(127,x=-32768),body(0,x=0),body(-1,x=-2)]
  for b in vals[:2]:assert publish(m,b)==1
  p=m.run(PEEK,EQ);before=nodes(m)
  for b in vals[2:]:assert publish(m,b)==1
  assert m.run(PEEK,EQ)==p and nodes(m)[:2]==before
  got=[]
  for b in vals:
   p=m.run(PEEK,EQ);assert p==get(m) and payload(m,p)==b
   got.append(b.hex());free(m,p)
  assert m.run(PEEK,EQ)==get(m)==0
  return dict(peek_held_oldest_while_new_appends=True,actual_order=got,
              no_new_heap_wrapper=True,peek_no_notification_contract=True)

def direct_wake(image):
 rows=[]
 for sign in (-127,127):
  with Arm(image,layout=S.LAYOUT)as m:
   setup(m);scheduler_fixture(m,True)
   assert m.byte(USB+0xd)==2 and m.u32(EQ+8)==USB and m.u32(EQ+12)==USB
   calls=observe_calls(m,(0xe0857d0,0xe0856d8,0xe085a66,0xe07ea88))
   b=body(sign);assert publish(m,b)==1
   p=m.u32(USB+0x10)
   assert p and m.byte(USB+0xd)==0x80 and payload(m,p)==b and m.u32(USB+0x88)==0
   assert nodes(m)==[] and m.u32(EQ+8)==m.u32(EQ+12)==EQ+8
   assert m.u32(KERNEL+0x18)==MOTION_TCB and m.reg("basepri")==0
   assert len([x for x in calls if x[0]==0xe085a66])==1 and not [x for x in calls if x[0]==0xe07ea88]
   # The awakened get's native return would use tcb+0x10; we did not execute
   # a context switch. Release its owned allocation once in the virtual fixture.
   free(m,p)
   rows.append(dict(wheel=sign,native_delivery_to_waiting_tcb=True,head_fifo_stays_empty=True,
                    current_higher_priority_motion_remains_ready=True,actual_context_switch=False))
 return rows

def completion_no_wake(image):
 rows=[]
 # Last completion, continuation, and ordinary driver allocation/enqueue
 # rejection of the next head. No real USB timing or IRQ priority assumed.
 for n,error in ((1,"ok"),(3,"ok"),(3,"allocfail"),(3,"enqueuefail")):
  with Arm(image,layout=S.LAYOUT)as m:
   f=setup(m,True,start=24)
   for i in range(n):assert publish(m,body(i+1))==1;worker(m)
   assert depth(m)==n and len(f.pending)==1 and nodes(m)==[]
   # Genuine queue get reaches its existing wait path on empty FIFO; stop
   # before scheduler. Use a separate ordinary waiting-state fixture below.
   scheduler_fixture(m,True)
   before=(bytes(m.uc.mem_read(EQ,16)),bytes(m.uc.mem_read(USB,200)))
   calls=observe_calls(m,(0xe0857d0,0xe0856d8,0xe085a66,0xe07df70))
   f.result=error;f.consume()
   after=(bytes(m.uc.mem_read(EQ,16)),bytes(m.uc.mem_read(USB,200)))
   assert before==after and m.byte(USB+0xd)==2 and depth(m)==n-1 and not calls
   assert len(f.pending)==int(n>1 and error=="ok")
   rows.append(dict(ordinary_ring_before=n,ring_after=depth(m),next_submit_status=error,
    pending_driver_transfer=len(f.pending),source_fifo_waiter_unchanged=True,
    source_fifo_append_or_wake_calls=0))
 return rows

def retry_after_input(image):
 rows=[]
 for error in ("allocfail","enqueuefail"):
  for later in (False,True):
   with Arm(image,layout=S.LAYOUT)as m:
    f=setup(m,True,result=error)
    releases=observe_calls(m,(FREE,))
    b=body(-127,x=32767);assert publish(m,b)==1;old=nodes(m);worker(m)
    assert len(releases)==1 and releases[0][1]==old[0] and nodes(m)==[]
    assert depth(m)==1 and not f.pending and m.u32(BUSY)==0
    f.result="ok"
    if not later:
     # Native queue get K_FOREVER actually selects its wait-list helper.
     # Stop BEFORE scheduler/context switch; virtual lock remains held at the
     # paused native callsite, and the entire virtual machine is discarded.
     m.ends.add(WAIT_ENTRY);m.run(ENTRY)
     assert m.reg("pc")==WAIT_ENTRY and m.reg("r0")==EQ+8 and m.reg("basepri")==0x60
     assert m.u32(EQ)==0 and not f.pending and depth(m)==1
     rows.append(dict(initial_driver_error=error,later_source_message=False,ordinary_worker_enters_existing_empty_fifo_wait=True,
           report_ring_pending=1,hardware_descriptor_pending=0,actual_context_switch_not_executed=True))
    else:
     # Conditional normal queue append before the consumer starts its next
     # get; this models existing ordinary per-input retry, not automatic wake.
     b2=body(127,x=-32768);assert publish(m,b2)==1;worker(m)
     assert nodes(m)==[] and depth(m)==2 and len(f.pending)==1
     assert f.pending[0][1]==b
     f.consume();assert f.pending[0][1]==b2 and depth(m)==1
     f.consume();assert not f.pending and depth(m)==0 and len(releases)==2
     rows.append(dict(initial_driver_error=error,later_source_message=True,
          ordinary_input_loop_retries_head=True,accepted_extreme_reports_in_order=[b.hex(),b2.hex()],
          native_messages_released=2,physical_transmission_unmeasured=True))
 return rows

def original_resume(image):
 rows=[]
 with Arm(image,layout=S.LAYOUT)as m:
  f=setup(m,True,result="allocfail")
  for i in range(3):assert publish(m,body(i+1))==1;worker(m)
  assert depth(m)==3 and not f.pending and nodes(m)==[]
  scheduler_fixture(m,True)
  before=bytes(m.uc.mem_read(EQ,16))
  m.run(SUSPEND);assert m.byte(USB+0xd)==0x12 and depth(m)==3
  assert bytes(m.uc.mem_read(EQ,16))==before
  m.run(RESUME);assert m.byte(USB+0xd)==2 and depth(m)==0
  assert bytes(m.uc.mem_read(EQ,16))==before and m.u32(EQ+8)==USB
  rows.append(dict(kind="waiting_source_owner",native_thread_state=[2,18,2],report_ring_depth=[3,3,0],
                   source_fifo_waiter_preserved=True,report_space_reset_did_not_wake=True))
 with Arm(image,layout=S.LAYOUT)as m:
  f=setup(m,True,result="allocfail")
  for i in range(4):assert publish(m,body(i+1))==1
  worker(m);assert depth(m)==1 and not f.pending
  remaining=nodes(m);assert len(remaining)==3
  # Stop ordinary native consumer after actual GET returned a message into
  # its saved local owner (r4). No manual input pointer reconstruction.
  m.ends.add(0x23002cd0);m.run(ENTRY);m.ends.remove(0x23002cd0)
  held=m.reg("r4");assert held==remaining[0] and nodes(m)==remaining[1:] and payload(m,held)==body(2)
  context=m.uc.context_save();old_fifo=bytes(m.uc.mem_read(EQ,16))
  scheduler_fixture(m,False)
  # Execute original suspend/resume in separate virtual stack/current-thread
  # fixture. This supplies an ordering, not actual context-switch timing.
  def other(entry):
   m.setreg("sp",S.LAYOUT.stack-0x8000);m.setreg("lr",m.stop|1)
   m.uc.emu_start(entry|1,m.stop,count=20000);assert m.reg("pc")==m.stop
  other(SUSPEND);assert depth(m)==1 and m.byte(USB+0xd)==16
  assert payload(m,held)==body(2) and bytes(m.uc.mem_read(EQ,16))==old_fifo
  other(RESUME);assert depth(m)==0 and m.byte(USB+0xd)==0x80
  assert payload(m,held)==body(2) and nodes(m)==remaining[1:]
  m.uc.context_restore(context)
  # Resume exact stopped native ordinary event consumer. Its old owner has
  # not been canceled and it can append after ring reset.
  f.result="ok";m.ends.add(LOOP_END);m.uc.emu_start(0x23002cd0|1,m.stop,count=20000);m.ends.remove(LOOP_END)
  assert m.reg("pc")==LOOP_END and depth(m)==1 and f.pending[0][1]==body(2)
  worker(m);worker(m);assert depth(m)==3 and nodes(m)==[]
  seen=[]
  while f.pending:
   seen.append(f.pending[0][1]);f.consume()
  assert seen==[body(2),body(3),body(4)] and depth(m)==0
  rows.append(dict(kind="ordinary_dequeued_owner_and_fifo_backlog",native_report_ring_reset_dropped_prior_record_in_fixture=True,
                   pre_suspend_dequeued_pointer_survived=True,remaining_source_fifo_survived=True,
                   modeled_report_order_after_resume=[2,3,4],ordinary_owner_resumed_at_actual_native_boundary=True,
                   supplied_schedule_not_measured=True,stock_backlog_policy_unknown=True))
 return rows

def static_pair(im,stock):
 # Known normal queue calls and literals; no inference about unobserved
 # arbitrary dynamic callers beyond this finite direct/pointer audit.
 ranges=((SRC,0x98),(GET,0x64),(PEEK,8),(FREE,0x0e),(0xe0856d8,0xd0),(SUSPEND,0x12),(RESUME,0x14),(0xe08048a,0x12))
 assert all(im.get(a,n)==stock.get(a,n)for a,n in ranges)
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 targets={FIRST,GET,PEEK,0xe0857d0,0x230068d8,0x23002c5c,SUSPEND,RESUME}
 refs={a:[]for a in targets};lits={a:[]for a in targets};queue_literal=[]
 for base,data in [(im.base,im.data)]+[(dst,im.get(src,n))for src,dst,n in S.LAYOUT.copies]:
  for key in list(targets)+[EQ]:
   p=struct.pack("<I",key|1 if key!=EQ else key);idx=data.find(p)
   while idx!=-1:
    (queue_literal if key==EQ else lits[key]).append(base+idx);idx=data.find(p,idx+1)
  for i in range(0,len(data)-3,2):
   h=data[i]|(data[i+1]<<8)
   if h&0xf800 not in (0xe000,0xf000)and h&0xf000!=0xd000:continue
   ins=next(d.disasm(data[i:i+4],base+i,1),None)
   if ins and ins.mnemonic.startswith("b")and ins.op_str.startswith("#"):
    try:t=int(ins.op_str[1:],0)&~1
    except ValueError:continue
    if t in refs:refs[t].append(ins.address)
 assert refs[0x230068d8]==[0x23002cf6]
 assert lits[FIRST]==[0xe08f1f4,0x230068dc]
 assert refs[0x23002c5c]==[COMPLETE]
 assert refs[SUSPEND]==[0xe06d568] and refs[RESUME]==[0xe06d402]
 assert queue_literal==[0xe06e030,0xe08b630,0x23002d18]
 return dict(queue_literal_sites=[hex(x)for x in queue_literal],
        direct={hex(a):[hex(x)for x in refs[a]]for a in sorted(targets)},
        pointer_literals={hex(a):[hex(x)for x in lits[a]]for a in sorted(targets)},
        ordinary_source_enqueue_and_heap_get_free_same_between_images=True,
        scoped_finite_direct_and_literal_scan=True)

def main():
 for p,h in PINS.items():assert sha(R/p)==h,p
 im,stock=pinned();out=dict(physical_device_access=False,firmware_changed=False,
   native_heap_initialized_in_virtual_memory=True,static=static_pair(im,stock))
 for name,image in (("stock",stock),("W134",im)):
  out[name]=dict(isolated_heap=native_heap_fifo(image),peek_append=peek_append(image),
   actual_ordinary_message_waiter_delivery=direct_wake(image),native_usb_completion=completion_no_wake(image),
   initial_driver_failure_and_optional_later_input=retry_after_input(image),native_suspend_resume=original_resume(image))
 assert out["stock"]==out["W134"]
 out["conclusion"]=["Original intrusive FIFO has a non-destructive peek and nonblocking get.",
   "Existing append wakes only a waiter on the ordinary event FIFO; a completion frees report-ring capacity but does not notify this waiter.",
   "Original failed USB submit leaves head retained; next ordinary input worker iteration can retry. With no future input, existing path reaches empty event FIFO wait and no driver completion is possible.",
   "Original resume resets report rings and resumes thread, but keeps existing FIFO wait state/queued messages/previously dequeued owner; not a flush-or-epoch contract.",
   "Native shared heap bounds isolated fresh case; retaining a message consumes allocation even when unlinked.",
   "No complete existing capacity-wake + ownership + epoch contract proved: do not integrate W150 arithmetic or change 115us or produce firmware."]
 print(json.dumps(out,indent=2))
if __name__=="__main__":main()

