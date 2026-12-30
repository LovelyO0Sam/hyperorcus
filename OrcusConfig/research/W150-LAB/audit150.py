"""W150 ordinary USB source-level contract / original native path audit.
No firmware edits or generated executable image. Existing original code runs
only in a virtual CPU; candidate calculation is a Python reference applied to
virtual data at a reached, ordinary merge boundary, not patched instructions.
No physical HID or MMIO, transport timing and context switches are fixtures.
"""
from pathlib import Path
import sys,json,struct
HERE=Path(__file__).resolve().parent
R=HERE.parent
sys.path.insert(0,str(R/"W149-LAB"))
from audit149 import Arm,S,pinned,depth,Consumer,DATA,FIRST,Q,sha,producer_templates
from audit import instructions
from phase_usb_submit_lifecycle import COMPLETE,BUSY,STABLE,MODE,CONNECTED,DESCRIPTOR
from merge_contract import *
MERGE=0x23002bd2
REFUSE=0x23002c0e
UNLOCKED=0x23002b38
END=0x23002cf6
ENTRY=0x23002cbc

def body(w,x=5,y=-3,pan=0,res=0,button=0):
 return struct.pack("<BbhhbB",button,w,x,y,pan,res)
def info(m):
 return bytes(m.uc.mem_read(Q,640)),bytes(m.uc.mem_read(STABLE,8)),bytes(m.uc.mem_read(DESCRIPTOR,32))
def record(m,slot):
 return Q+14+slot*25
def finish(m,start,expected):
 m.uc.emu_start(start|1,m.stop,count=20000)
 assert m.reg("pc")==expected,hex(m.reg("pc"))
def input_event(m,payload,kind=3):
 m.uc.mem_write(DATA,bytes(4)+bytes([len(payload),kind])+payload)
def raw_publish(c,payload,kind=3):
 m=c.m; n=len(c.freed);input_event(m,payload,kind);m.ends.add(END);m.run(ENTRY);m.ends.remove(END);assert len(c.freed)==n+1 and m.reg("pc")==END
 assert c.freed[-1]==DATA
 return c.ret[-1]
def fill(m,c,old,n=25):
 assert depth(m)==0
 for i in range(n):assert raw_publish(c,old)==1
 assert depth(m)==n
def drain(c):
 seen=[]
 while depth(c.m) or c.f.pending:
  if c.f.pending:seen.append(c.f.pending[0][1])
  c.service()
  assert len(seen)<=27
 return seen

def exhaustive():
 counts={"merge":0,"invalid":0,"overflow":0,"strict_direction":0,"strict_merge":0}
 for a in range(-128,128):
  for b in range(-128,128):
   x=body(a);y=body(b)
   context=dict(full=True,tail_not_head=True,same_live_epoch=True,locked=True)
   r=checked_wheel(x,y,**context);s=checked_wheel(x,y,**context,strict=True)
   legal=in_range(a) and in_range(b)
   representable=legal and in_range(a+b)
   if representable:
    assert r.decision==Decision.MERGE and r.wheel==a+b
    z=with_wheel_only(x,r);assert decode(z)==(0,a+b,5,-3,0,0)
    counts["merge"]+=1
    if a*b<0:assert s.decision==Decision.DEFER and s.reason=="wheel direction reversal";counts["strict_direction"]+=1
    else:assert s.decision==Decision.MERGE and s.wheel==a+b;counts["strict_merge"]+=1
   else:
    assert r.decision==s.decision==Decision.DEFER and r.wheel is None
    counts["invalid" if not legal else "overflow"]+=1
    try:with_wheel_only(x,r);raise AssertionError("committed refusal")
    except ValueError:pass
   assert x==body(a) and y==body(b)
 assert sum(counts[k]for k in ("merge","invalid","overflow"))==65536
 gated=0
 for flag in ("locked","full","tail_not_head","same_live_epoch"):
  c=dict(full=True,tail_not_head=True,same_live_epoch=True,locked=True)
  c[flag]=False
  r=checked_wheel(body(1),body(2),**c)
  assert r.decision==(Decision.RETRY_SPACE if flag=="full"else Decision.DEFER);gated+=1
 return dict(byte_domain_pairs=65536,counts=counts,gate_negatives=gated)

def native_checked(c,new,expect,native_preserve=False):
 m=c.m;input_event(m,new);m.ends.update((MERGE,END));m.run(ENTRY)
 assert m.reg("pc")==MERGE,"expected actual normal full-tail route"
 before=info(m);base=m.reg("basepri");sp=m.reg("sp");ptr=m.reg("r1")
 a,e,wr,rd,cap,lim=m.uc.mem_read(Q,6);assert cap==25 and base==0x60
 old_body=bytes(m.uc.mem_read(ptr+2,8));new_body=bytes(m.uc.mem_read(sp+2,8))
 # Normal builder uses current native cached button rather than input first byte.
 assert ptr==record(m,(wr-1)%cap)
 assert new_body[1:]==new[1:]
 r=checked_wheel(old_body,new_body,full=bool(a),tail_not_head=ptr!=record(m,rd),same_live_epoch=True,locked=True)
 assert r.decision==expect
 m.ends.remove(MERGE)
 if r.decision==Decision.MERGE:
  after_body=with_wheel_only(old_body,r)
  # Only virtual-data effect of source reference. No executable byte is changed.
  m.uc.mem_write(ptr+3,after_body[1:2]);finish(m,MERGE,END)
 elif native_preserve:
  # For the explicit race control, demonstrate only original behavior.
  finish(m,MERGE,END)
 else:
  # Original native failure/lock restore path; prove downstream ownership gap.
  finish(m,REFUSE,END)
 m.ends.remove(END)
 assert m.reg("basepri")==0 and c.freed[-1]==DATA
 after=info(m)
 if r.decision==Decision.MERGE:
  assert c.ret[-1]==1
  assert bytes(m.uc.mem_read(ptr+3,1))==struct.pack("<b",r.wheel)
  assert before[1:]==after[1:]
  delta=[i for i,(v,z)in enumerate(zip(before[0],after[0]))if v!=z]
  assert set(delta)<=set(range(ptr-Q+2,ptr-Q+8)),delta
 else:
  assert c.ret[-1]==0 and before==after    # but native consumer still frees
 return old_body,new_body,r

def ordinary_cases(image):
 results=[]
 # Raw values -128 are an invalid descriptor negative control, not a physical wheel claim.
 cases=[(1,-2),(-1,2),(0,-1),(0,1),(127,0),(-127,0),(126,1),(-126,-1),
        (127,1),(-127,-1),(127,127),(-127,-127),(-128,1),(1,-128)]
 for slot in (0,24):
  for old,new in cases:
   with Arm(image,layout=S.LAYOUT) as m:
    c=Consumer(m,{},slot);fill(m,c,body(old));m.run(FIRST);assert len(c.f.pending)==1
    before=c.f.pending[0][1];release_count=len(c.freed)
    d=Decision.MERGE if in_range(old) and in_range(new) and in_range(old+new)else Decision.DEFER
    native_checked(c,body(new),d)
    assert len(c.freed)==release_count+1 and c.f.pending[0][1]==before
    seen=drain(c)
    assert len(seen)==25
    assert [decode(z)[1]for z in seen[:-1]]==[old]*24
    if d==Decision.MERGE:
     assert c.sums==[25*old+new,130,-78]
     assert decode(seen[-1])[2:4]==(10,-6)
    else:
     assert c.sums==[25*old,125,-75]
     assert seen[-1]==body(old)
    candidate_sum=list(c.sums)
    candidate_seen=list(seen)
   with Arm(image,layout=S.LAYOUT)as m:
    baseline=Consumer(m,{},slot);fill(m,baseline,body(old));m.run(FIRST)
    assert raw_publish(baseline,body(new))==1
    stock_seen=drain(baseline)
    assert baseline.sums==[25*old,130,-78] and len(stock_seen)==25
    if d==Decision.MERGE:
     assert candidate_seen[:-1]==stock_seen[:-1]
     assert candidate_seen[-1][:1]+candidate_seen[-1][2:]==stock_seen[-1][:1]+stock_seen[-1][2:]
    results.append(dict(start_slot=slot,old_wheel=old,new_wheel=new,decision=d.value,reported_total=candidate_sum,unmodified_baseline_total=baseline.sums,
                        event_freed_even_on_refusal=True,inflight_payload_unchanged=True))
 return results

def near_full_cases(image):
 rows=[]
 for slot in (0,24):
  for old,new in ((127,127),(-127,-127),(1,-2),(-128,1)):
   with Arm(image,layout=S.LAYOUT) as m:
    c=Consumer(m,{},slot);fill(m,c,body(old),24);m.run(FIRST)
    # No merge hook reached; ordinary push remains original even if
    # arithmetic coalescing would refuse (invalid -128 is negative control).
    m.ends.add(MERGE)
    assert raw_publish(c,body(new))==1
    m.ends.remove(MERGE)
    assert depth(m)==25
    seen=drain(c);assert len(seen)==25 and decode(seen[-1])[1]==new
    assert c.sums==[24*old+new,125,-75]
    rows.append(dict(start_slot=slot,old=old,new=new,ordinary_no_merge=True))
 return rows

def failure_lifecycle(image):
 rows=[]
 for slot in (0,24):
  for allocerr in ("allocfail","enqueuefail"):
   for action in ("retry","reconnect"):
    with Arm(image,layout=S.LAYOUT)as m:
     c=Consumer(m,{},slot);fill(m,c,body(1));native_checked(c,body(-2),Decision.MERGE)
     c.f.result=allocerr;m.run(FIRST);assert depth(m)==25 and not c.f.pending and m.u32(BUSY)==0
     c.f.result="ok";m.run(FIRST);assert c.f.pending and depth(m)==25
     if action=="reconnect":
      # Driver-disable is success-stubbed, unknown actual host delivery.
      c.f.lifecycle(1);assert not c.f.pending and m.byte(MODE)==0
      assert depth(m)==25
      c.f.lifecycle(5);assert m.byte(MODE)==2 and m.u32(BUSY)==0
      m.run(FIRST);assert c.f.pending
     c.f.result=allocerr;c.service()
     assert len(c.f.pending)==0 and m.u32(BUSY)==0 and depth(m)==24 and c.reports==1
     c.f.result="ok";m.run(FIRST)
     seen=drain(c);assert len(seen)==24 and c.sums==[23,130,-78] and c.reports==25
     rows.append(dict(slot=slot,driver_fail=allocerr,action=action,modeled_received_reports=25,
                      simulated_wheel_xy=c.sums,real_host_delivery_before_cancel_unknown=action=="reconnect"))
 return rows

def semantics(image):
 rows=[]
 for kind in ("button","pan","xy_positive","xy_negative","direction"):
  with Arm(image,layout=S.LAYOUT)as m:
   c=Consumer(m,{},0)
   old,new={"button":(body(1),body(2)),"pan":(body(1,pan=1),body(2,pan=2)),
      "xy_positive":(body(1,x=32767),body(2,x=1)),
      "xy_negative":(body(1,x=-32768),body(2,x=-1)),
      "direction":(body(1),body(-1))}[kind]
   fill(m,c,old);m.run(FIRST)
   if kind=="button":
    assert raw_publish(c,bytes([1]),kind=2)==1 and depth(m)==25
   old_body,new_body,r=native_checked(c,new,Decision.MERGE)
   strict=checked_wheel(old_body,new_body,full=True,tail_not_head=True,same_live_epoch=True,locked=True,strict=True)
   assert strict.decision==Decision.DEFER
   seen=drain(c)
   # Native original nonwheel behavior is preserved exactly by source reference;
   # strict contract refuses because a complete input event cannot be represented.
   expected_last={"button":(1,3,10,-6,0,0),"pan":(0,3,10,-6,1,0),
      "xy_positive":(0,3,32767,-6,0,0),"xy_negative":(0,3,-32768,-6,0,0),
      "direction":(0,0,10,-6,0,0)}[kind]
   assert decode(seen[-1])==expected_last
   rows.append(dict(kind=kind,old=decode(old_body),new=decode(new_body),minimal_wheel_aggregate=decode(seen[-1]),
                    strict_refusal=strict.reason,exact_report_chronology_not_preserved=True))
 return rows

def completion_interleave(image):
 # One ordinary completion supplied before fallback acquires existing lock.
 # This is a conditional native interleaving, not measured hardware reachability.
 with Arm(image,layout=S.LAYOUT)as m:
  c=Consumer(m,{},24);fill(m,c,body(1));m.run(FIRST)
  input_event(m,body(2));m.ends.update((UNLOCKED,MERGE,END));m.run(ENTRY)
  assert m.reg("pc")==UNLOCKED and m.reg("basepri")==0 and depth(m)==25
  state=m.uc.context_save();desc,payload=c.f.pending.pop()
  assert desc==DESCRIPTOR and payload==body(1)
  m.setreg("sp",S.LAYOUT.stack-0x8000);m.setreg("lr",m.stop|1)
  m.uc.emu_start(COMPLETE|1,m.stop,count=20000);assert m.reg("pc")==m.stop
  m.uc.context_restore(state)
  assert depth(m)==24 and c.f.pending
  c.sums=[1,5,-3];c.reports=1
  m.ends.remove(UNLOCKED);finish(m,UNLOCKED,MERGE)
  a,e,wr,rd,cap,lim=m.uc.mem_read(Q,6);assert not a and m.reg("basepri")==0x60
  ptr=m.reg("r1");assert ptr==record(m,(wr-1)%cap)
  old=bytes(m.uc.mem_read(ptr+2,8));new=bytes(m.uc.mem_read(m.reg("sp")+2,8))
  ref=checked_wheel(old,new,full=bool(a),tail_not_head=ptr!=record(m,rd),locked=True,same_live_epoch=True)
  assert ref.decision==Decision.RETRY_SPACE
  # Existing original merge happens despite newly observed free slot.
  m.ends.remove(MERGE);finish(m,MERGE,END);m.ends.remove(END)
  assert c.ret[-1]==1 and len(c.freed)==26
  drain(c);assert c.sums==[25,130,-78]
  return dict(before_failed_enqueue_depth=25,after_supplied_completion_depth=24,
   stock_still_merged=True,reference_retry_ordinary_enqueue=True,stock_wheel_sum=25,expected_sum=27,
   hardware_interleave_unmeasured=True)


def source_gate_and_mode(image):
 rows=[]
 wired_flag=0x2300e70d
 for wired in (0,1):
  for mode in range(4):
   for allocok in (False,True):
    with Arm(image,layout=S.LAYOUT)as m:
     m.uc.mem_write(wired_flag,bytes([wired]));m.uc.mem_write(MODE,bytes([mode]))
     m.put32(0x2300bb8c,0);m.uc.mem_write(DATA,body(1));posted=[]
     m.stub(0xe07ea68,value=0x23022080 if allocok else 0)
     def post(c):
      a=c.reg("r1")
      posted.append((c.reg("r0"),c.byte(a+5),bytes(c.uc.mem_read(a+6,c.byte(a+4)))))
      return 0
     m.stub(0xe0857d0,effect=post)
     ret=m.run(0xe06df88,3,DATA,8)
     expected=bool(wired and mode==2 and allocok)
     assert ret==int(expected)
     assert posted==([(0x230093cc,3,body(1))]if expected else [])
     rows.append(dict(wired_flag=wired,mode=mode,allocation_fixture=allocok,queued=expected))
 with Arm(image,layout=S.LAYOUT)as m:
  c=Consumer(m,{},0);fill(m,c,body(1),1);m.run(FIRST)
  c.f.lifecycle(1);assert m.byte(MODE)==0 and not c.f.pending and depth(m)==1
  # Already-posted native ordinary message supplied after disconnect, not
  # a new source publication. Consumer does not gate by current USB mode.
  assert raw_publish(c,body(-2))==1 and depth(m)==2
  m.run(FIRST);assert not c.f.pending
  c.f.lifecycle(5);assert m.byte(MODE)==2
  m.run(FIRST);seen=drain(c)
  assert [decode(x)[1]for x in seen]==[1,-2]
  cross=dict(old_message_supplied_after_disconnect=True,ordinary_consumer_keeps_it=True,
             queued_after_reconnect=2,simulated_wheel_order=[1,-2],
             allowed_stock_backlog_policy_unknown=True,
             actual_cancellation_delivery_and_mode_epoch_unknown=True)
 return dict(ordinary_wired_entry_cases=rows,conditional_already_queued_on_disconnect=cross)

def usb_worker_init(image):
 from audit import UC_HOOK_CODE
 with Arm(image,layout=S.LAYOUT)as m:
  tcb=0x2300a760;m.uc.mem_write(tcb+0xe,b"\xaa\xff")
  # Other ordinary USB initialization helper is external to this TCB creation.
  m.stub(0xe0734fc,value=0);seen=[]
  m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:seen.append((m.reg("r0"),m.reg("r3"),m.u32(m.reg("sp")+0xc))),
             begin=0xe07dbd0,end=0xe07dbd0)
  m.ends.add(0xe07dc04);m.run(0xe06de94)
  assert seen==[(tcb,ENTRY|1,9)]and m.byte(tcb+0xe)==9 and m.byte(tcb+0xf)==0 and m.byte(tcb+0xd)==4
  return dict(priority=9,initial_scheduler_lock=0,initial_not_started_state=4,actual_context_switch_emulated=False)

def static_audit(im,stock):
 # Known ordinary native descriptor and source ownership only.
 desc=im.get(0xe08a09f,0x5b)
 assert desc==stock.get(0xe08a09f,0x5b) and desc.count(bytes.fromhex("1581257f750895018106"))==2
 assert bytes.fromhex("09381581257f750895018106")in desc
 assert bytes.fromhex("0a38021581257f750895018106")in desc
 ranges=((0x23002bb2,0x5c),(ENTRY,0x5a),(0x23002c5c,0x56),(0x23002dc0,0x46),(0x23002e08,0x52))
 checks=[]
 for a,n in ranges:
  p=S.flash_source(a);same=im.get(p,n)==stock.get(p,n)
  checks.append(dict(native_address=hex(a),length=n,identical=same))
 assert checks[0]["identical"] and checks[1]["identical"] and checks[2]["identical"] and checks[4]["identical"]
 # W134 earlier ordinary peek optimization differs; avoid
 # assuming the whole head-copy wrapper byte-identical.
 assert im.u32(0xe06dedc)==ENTRY|1 and im.u32(0xe06ded8)==0x2300a760
 assert im.u32(S.flash_source(0x23006880)+4)==0xe07d6ed
 assert im.u32(S.flash_source(0x230069c8)+4)==0xe085e8d
 assert im.u32(S.flash_source(0x230068d8)+4)==FIRST|1
 ptr=[]
 for base,data in [(im.base,im.data)]+[(dst,im.get(src,n))for src,dst,n in S.LAYOUT.copies]:
  needle=struct.pack("<I",ENTRY|1);i=data.find(needle)
  while i!=-1:ptr.append(base+i);i=data.find(needle,i+1)
 assert ptr==[0xe06dedc],ptr
 return dict(hid_wheel_and_pan_logical_range=[-127,127],hid_signed_xy_range=[-32768,32767],
             compared_regions=checks,known_consumer_entry=hex(ENTRY),ordinary_worker_priority=9,
             single_normal_consumer_pointer_literal=True,consumer_frees_after_both_returns=True,
             producer_success_means_message_queued_not_USB_delivered=True)

def abstract_ownership():
 # Reference-only, not an existing native mechanism: deferred message must
 # retain ownership in same epoch with FIFO blocking until proven acceptance.
 # Refusal cannot release message; external cancellation must invalidate pending.
 rows=0
 for initial in (-127,127):
  for incoming in (-127,127):
   for reconnect in (False,True):
    for failed_submission in (False,True):
     for space in (False,True):
      ids=[];pending="event";old_epoch=1;new_epoch=2 if reconnect else 1
      # No source event accepted on overflow; for representable cases assume
      # strict exact semantic gates happen before commit, but still no native owner.
      r=checked_wheel(body(initial),body(incoming),full=True,tail_not_head=True,same_live_epoch=True,locked=True,strict=True)
      assert r.decision==Decision.DEFER  # both same-sign extreme or sign reversal
      if new_epoch!=old_epoch:pending=None # cancel, never replay into next epoch
      elif space: # accept as independent queue insertion (not physical completion)
       ids.append("event");pending=None
      # Failed driver submission is not a second source-event acceptance.
      if failed_submission:assert len(ids)<=1
      assert len(ids)<=1 and ((pending is None) or not ids)
      if reconnect:assert not ids and pending is None
      rows+=1
 return dict(reference_only=True,ownership_cases=rows,no_native_wait_or_reset_or_wake_contract_established=True)

def main():
 assert sha(R/"W149-LAB/audit149.py")=="c62068b0bd9d09d9ad85771c1e67d279eddbE300e9b3fa7c92759d928c66e14d".lower()
 assert sha(R/"W149-LAB/evidence.json")=="4f250b7cc23feA5785c41cb85c61f1f71aaad44ac729aa2d438822ec8a3e5066".lower()
 im,stock=pinned();out=dict(no_firmware_output=True,no_device_access=True,static=static_audit(im,stock),exhaustive=exhaustive())
 for name,image in (("stock",stock),("W134",im)):
  out[name]=dict(actual_native_worker_templates={k:v.hex()for k,v in producer_templates(image).items()},
   ordinary_full_ring=ordinary_cases(image),near_full_original=near_full_cases(image),
   lifecycle=failure_lifecycle(image),semantics=semantics(image),conditional_completion_interleave=completion_interleave(image),source_mode_gate=source_gate_and_mode(image),worker_init=usb_worker_init(image))
 assert out["stock"]==out["W134"]
 out["reference_owner"]=abstract_ownership()
 out["candidate_deployable"]=False
 out["blockers"]=["Native consumer frees failed event; no proven same-epoch retain-and-wake.",
    "Refusing overflow would additionally discard incoming XY/button/pan compared with stock.",
    "Current merge folds sign reversals and button changes and discards pan; sum conservation is not report chronology.",
    "Actual USB delivery before cancel and mode-switch ownership not proven.",
    "Cannot add unproven memory, waiter, clock, priority, ring capacity or transport changes."]
 print(json.dumps(out,indent=2))
if __name__=="__main__":main()





