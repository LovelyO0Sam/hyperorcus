"""W155 conditional source-level design audit: one ordinary report ring.
No binary firmware change/output or physical device/MMIO access. Actual ordinary
native instructions are replayed in the existing local virtual CPU. Reference
substitution calls only known original normal source, ring and submit functions;
no changed instruction bytes. Controlled producer/preemption and transport
completion boundaries are explicitly modeled, not physical occurrence evidence.
"""
from pathlib import Path
import sys,json,struct
HERE=Path(__file__).resolve().parent;R=HERE.parent
sys.path.insert(0,str(R/'W154-LAB'))
from audit154 import *
from audit153 import child_call
from audit151 import ENTRY,LOOP_END
from unicorn import UC_HOOK_CODE
DIRECT_CALL=0x23002902;DIRECT_RETURN=0x23002906;DIRECT_SUBMIT=0x230068c0
TYPE2=0x23002a18;FIRST=0xe06e0d8;PUSH=0xe06e9a8;PUSH_LOCK_BOUNDARY=0xe06e9d4
PINS155={'W154-LAB/audit154.py':'8a70f097025f960aeb8b6b81a68b5e8cbc9e40a56e32bd46e3ad9bde5ff8350c',
 'W154-LAB/evidence.json':'d0c8ea6d54eb942d65b032c15561269a6582c1fd9b492c4c4e407df529abf681',
 'W153-LAB/audit153.py':'05661f2fa5beeea67b8cd41db1881a4cbe6036da9dd7db0f69643c98820ceba2'}

def press(a,idx=1,reference=True):
 """Only an isolated ready empty-ring same-epoch experiment. Replace the
 original direct submit call at its virtual stop boundary via local child calls.
 Original mapping prefix and suffix run unchanged. This is not a patch or proven
 concurrency strategy. Caller supplies known good epoch; ordinary negative cases
 use stock behavior separately, not a candidate fallback that might drop edges.
 """
 m=a.m;current(m,BUTTON_TCB,2)
 assert m.byte(MODE)==2 and m.byte(CONNECTED)==1 and not depth(m) and not m.u32(BUSY) and not a.live
 m.uc.mem_write(0x23022500,bytes([idx,0,0,0,0]));m.ends.add(DIRECT_CALL)
 m.run(WHEEL_MAP,1,1,idx,0x23022500);m.ends.remove(DIRECT_CALL)
 assert m.reg('pc')==DIRECT_CALL and m.reg('r1')==8
 src=m.reg('r0');b=hx(m.uc.mem_read(src,8));c=m.uc.context_save();sp=m.reg('sp');calls=[]
 hook=m.uc.hook_add(UC_HOOK_CODE,lambda u,p,n,_:calls.append(p))
 try:
  if reference:
   # Exact original ordinary type-2 prepare/empty-ring append as used for
   # release, using the already constructed ordinary button-state byte.
   ok=child_call(m,sp,TYPE2,2,src,1);assert ok==1 and depth(m)==1
   n=len(calls);child_call(m,sp,FIRST)
   # Native FIRST returns no useful status contract. Resume original direct
   # mapping suffix without pretending transport success; actual BUSY/queue
   # reflect state. This original suffix does not branch on submit result.
   ret=0
  else:n=0;ret=child_call(m,sp,DIRECT_SUBMIT,src,8)
 finally:m.uc.hook_del(hook)
 assert sum(p==0xe06ea84 for p in calls)==1
 m.uc.context_restore(c);m.setreg('r0',ret);m.uc.emu_start(DIRECT_RETURN|1,m.stop,count=20000)
 assert m.reg('pc')==m.stop and m.reg('basepri')==0
 return dict(payload=b,reference=reference,native_virtual_calls=len(calls),producer_calls=n,submit_calls=len(calls)-n,
  ring_depth=depth(m),busy=bool(m.u32(BUSY)),accepted_in_original_software_endpoint=bool(m.u32(a.ep)),
  immediate_attempt_without_extra_service_event=True)

def costs(image):
 rows=[]
 for speed in (0,1):
  for ref in (False,True):
   with Arm(image,layout=S.LAYOUT)as m:
    a=Native(m,image,speed=speed);r=press(a,reference=ref);assert r['accepted_in_original_software_endpoint']
    c=a.finish();a.close();assert c['native_pop_count']==int(ref)
    rows.append(dict(speed_fixture=speed,**r))
 return rows

def isolated_success(image):
 rows=[]
 for speed in (0,1):
  for start in (0,24):
   for count in (0,1,2):
    with Arm(image,layout=S.LAYOUT)as m:
     a=Native(m,image,start,speed);r=press(a);assert depth(m)==1 and a.accepted()[1]==report(1).hex()
     before=a.accepted();moves=[body(1,button=1),body(-2,-7,9,button=1)][:count]
     for b in moves:a.motion(b);assert a.accepted()==before
     assert depth(m)==1+count
     while m.u32(a.ep):a.finish()
     a.close();sent=[x['payload_at_completion_boundary']for x in a.results]
     assert sent==[report(1).hex()]+[b.hex()for b in moves] and all(x['native_pop_count']==1 for x in a.results)
     # Same press, followed by release only AFTER all earlier transfers finish.
     a.button(1,False);assert depth(m)==1 and a.accepted()[1]==report(0).hex();a.finish();a.close()
     rows.append(dict(speed_fixture=speed,start=start,motion_after_press=count,submitted_sequence=sent,
       completed_press_then_release=report(0).hex(),ordinary_one_pop_per_accepted_report=True,modeled_same_epoch_serial_order=True))
 return rows

def early_release(image):
 rows=[]
 for ref in (False,True):
  with Arm(image,layout=S.LAYOUT)as m:
   a=Native(m,image);press(a,reference=ref)
   r=a.accepted();a.button(1,False)
   # Original type2 release is consumed but only appended if report ring empty.
   # Baseline direct leaves ring empty, then late release gets wrongly popped;
   # reference holds press at ring head, so same original release is coalesced
   # into cached state, no second ring event. Both leave no release transfer.
   assert depth(m)==1 and a.accepted()==r and nodes(m)==[]
   head=payload_head(m);assert head==report(1 if ref else 0).hex()
   c=a.finish();a.close();assert c['payload_at_completion_boundary']==report(1).hex()
   rows.append(dict(reference=ref,ring_head_after_early_release=head,only_completed_payload=c['payload_at_completion_boundary'],
    no_pending_release_afterwards=True,no_future_motion_supplied=True,release_not_accepted_as_separate_ring_item=ref))
 # Rapid press/release while an actual motion report is in-flight is a normal
 # nonempty path, not intercepted by empty fast-path substitution. The native
 # type2 update consumes both source events but appends neither.
 with Arm(image,layout=S.LAYOUT)as m:
  a=Native(m,image);a.motion(body(1));before=a.accepted();a.button(1,True);a.button(1,False)
  assert depth(m)==1 and a.accepted()==before and nodes(m)==[]
  c=a.finish();a.close();assert c['payload_at_completion_boundary']==body(1).hex()
  rows.append(dict(existing_nonempty_motion_then_click_no_separate_edges=True,only_completed_payload=c['payload_at_completion_boundary']))
 return rows

def initial_failures(image):
 rows=[]
 for mode in ('allocfail','native_endpoint_inactive'):
  with Arm(image,layout=S.LAYOUT)as m:
   a=Native(m,image);flag=m.byte(a.ep+0x14)
   if mode=='allocfail':a.error='allocfail'
   else:m.uc.mem_write(a.ep+0x14,bytes([flag&~1])) # existing ordinary software gate fixture
   r=press(a);assert depth(m)==1 and not a.live and not m.u32(BUSY)
   a.error=None;m.uc.mem_write(a.ep+0x14,bytes([flag]))
   # W151 already established no independent retry; here show existing later
   # input resumes original head, now the earlier press (not dropped). Without
   # new input after rejection there is no accepted descriptor to complete.
   assert not m.u32(a.ep) and payload_head(m)==report(1).hex()
   a.motion(body(1,button=1));assert depth(m)==2 and a.accepted()[1]==report(1).hex()
   x=a.finish();y=a.finish();a.close();assert [x['payload_at_completion_boundary'],y['payload_at_completion_boundary']]==[report(1).hex(),body(1,button=1).hex()]
   rows.append(dict(initial_failure=mode,retained_press_no_inflight=True,new_input_triggers_existing_retry=True,ordered_completion=[short(x),short(y)]))
 return rows

def earlier_source_order(image):
 # Ordinary source FIFO receives earlier motion, original consumer not yet run.
 # A synchronous button path is higher-priority 2 vs source consumer 9; pushing
 # directly into report ring does not serialize against earlier source events.
 with Arm(image,layout=S.LAYOUT)as m:
  a=Native(m,image);current(m,MOTION_TCB,6);before_motion=body(1)
  assert publish(m,before_motion)==1 and len(nodes(m))==1 and depth(m)==0
  press(a);before=a.accepted();assert before[1]==report(1).hex() and len(nodes(m))==1
  a.drain_source();assert depth(m)==2 and a.accepted()==before
  x=a.finish();y=a.finish();a.close()
  assert [x['payload_at_completion_boundary'],y['payload_at_completion_boundary']]==[report(1).hex(),body(1,button=1).hex()]
  return dict(older_motion_source_accepted_first=True,synchronous_press_accepted_before_worker=True,
   supplied_earlier_source_payload=before_motion.hex(),actual_report_boundary_order=[x['payload_at_completion_boundary'],y['payload_at_completion_boundary']],
   earlier_motion_inherits_later_cached_button_state=True,source_fifo_and_report_ring_not_same_owner_order=True)

def capture_type2_record(image):
 # Actual ordinary native type2 release produces its original 16-byte record.
 # Use that exact existing format, never fabricate a new native record layout.
 with Arm(image,layout=S.LAYOUT)as m:
  a=Native(m,image);a.button(1,True);a.finish();rec=[]
  m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:rec.append(bytes(m.uc.mem_read(m.reg('r1'),m.reg('r2')))),begin=PUSH,end=PUSH)
  a.button(1,False);assert len(rec)==1 and len(rec[0])==16;assert payload_head(m)==report(0).hex();a.finish();a.close()
  return rec[0]

def push_full_and_interleave(image):
 rec=capture_type2_record(image);rows=[]
 for start in (0,24):
  with Arm(image,layout=S.LAYOUT)as m:
   a=Native(m,image,start)
   for i in range(25):a.motion(body(1,x=i+1,y=-i-1))
   assert depth(m)==25;before=hx(m.uc.mem_read(Q,640));inflight=a.accepted()
   current(m,BUTTON_TCB,2);m.uc.mem_write(DATA+0x20,rec);ret=m.run(PUSH,1,DATA+0x20,16)
   assert ret==0 and before==hx(m.uc.mem_read(Q,640)) and inflight==a.accepted()
   rows.append(dict(start=start,actual_native_full_push_rejected=True,ring_unchanged=True,ordinary_button_record=rec.hex(),
    if_caller_consumes_source_on_rejection_edge_not_retained=True))
  with Arm(image,layout=S.LAYOUT)as m:
   a=Native(m,image,start)
   for i in range(24):a.motion(body(1,x=i+1,y=-i-1))
   assert depth(m)==24;old=payload_head(m);old_desc=a.accepted();old_indices=list(m.uc.mem_read(Q,6))
   current(m,MOTION_TCB,6);new_motion=body(-2,-71,81);assert publish(m,new_motion)==1
   current(m,USB,9);m.ends.add(PUSH_LOCK_BOUNDARY);m.run(ENTRY);m.ends.remove(PUSH_LOCK_BOUNDARY)
   assert m.reg('pc')==PUSH_LOCK_BOUNDARY and m.reg('basepri')==0 and depth(m)==24
   assert m.byte(Q)==0 # native full check has passed, no lock yet
   ctx=m.uc.context_save()
   # Hypothetical extension to do ALL button edges from mapping context,
   # not existing production scheduling. Higher-priority button context
   # is an explicit virtual interleave. Actual known native PUSH executes.
   current(m,BUTTON_TCB,2);m.uc.mem_write(DATA+0x20,rec)
   ret=child_call(m,S.LAYOUT.stack-0x8000,PUSH,1,DATA+0x20,16)
   assert ret==1 and depth(m)==25 and m.byte(Q)==1 and m.byte(Q+2)==m.byte(Q+3)
   filled=list(m.uc.mem_read(Q,6));assert payload_head(m)==old and a.accepted()==old_desc
   current(m,USB,9);m.uc.context_restore(ctx);m.ends.add(LOOP_END);m.uc.emu_start(PUSH_LOCK_BOUNDARY|1,m.stop,count=20000);m.ends.remove(LOOP_END)
   assert m.reg('pc')==LOOP_END and m.reg('basepri')==0 and not nodes(m)
   actual=list(m.uc.mem_read(Q,6));assert actual[0]==1 and actual[2]!=actual[3]
   assert payload_head(m)==new_motion.hex()!=old and a.accepted()==old_desc
   rows.append(dict(start=start,conditional_second_producer_fills_last_slot_after_old_full_check=True,old_full_check_basepri_zero=True,
    pre_ring_flags_indices=old_indices,after_second_producer=filled,after_paused_producer_resumes=actual,
    old_inflight_head_original=old,overwritten_ring_head=payload_head(m),existing_accepted_stable_unchanged=old_desc[1],
    full_flag_conflicts_with_indices=True,source_worker_consumed_message=True,not_stock_second_producer_or_physical_occurrence=True))
 return rows

def lifecycle(image):
 with Arm(image,layout=S.LAYOUT)as m:
  a=Native(m,image);press(a);old,b=a.take();assert b==report(1).hex()
  states=[]
  for ev in (1,0,5):
   a.f.lifecycle(ev);states.append([m.byte(MODE),m.byte(CONNECTED),m.u32(BUSY),depth(m)])
  assert states==[[0,0,1,1],[1,1,1,1],[2,1,0,1]]
  # Old descriptor cancellation/delivery remains an external boundary; do not
  # assert that old press really reaches host nor real driver callback order.
  # Ordinary new motion after configuration causes original retained head to
  # enter the native endpoint software queue again, not a new epoch contract.
  a.motion(body(1,button=1));new,x=a.accepted();assert new!=old and x==b and depth(m)==2
  return dict(ordinary_lifecycle_states=states,old_press_report_retained_across_configuration=True,
   original_submits_retained_press_on_later_motion_after_reconnect=True,new_desc_distinct_from_old_fixture=True,
   physical_cancel_delivery_and_old_report_policy_unverified=True)

def main():
 for p,h in PINS155.items():assert sha(R/p)==h,p
 image,stock=pinned();out=dict(model_only=True,no_device=True,no_MMIO=True,no_firmware_or_original_modified=True,no_release_or_executable=True)
 for name,im in (('stock',stock),('W134',image)):
  out[name]=dict(instruction_audit=costs(im),isolated_same_epoch=isolated_success(im),early_release=early_release(im),failure=initial_failures(im),
   earlier_source_order=earlier_source_order(im),full_and_preemption=push_full_and_interleave(im),reconnect=lifecycle(im))
 a=dict(out['stock']);b=dict(out['W134']);a.pop('instruction_audit');b.pop('instruction_audit');assert a==b
 out['conclusion']='Isolated empty-ring type2 plus existing FIRST submits immediately and preserves later motion, but original early release semantics, older source ordering, capacity/full-check concurrency and lifecycle prevent safe deployment. No new production candidate.'
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()

