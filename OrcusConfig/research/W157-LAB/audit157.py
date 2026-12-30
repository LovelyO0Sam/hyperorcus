"""W157 read-only ordinary timing compatibility and host-only provenance audit.
No hardware, device/MMIO, permission changes, firmware building or output.
Native W134 ordinary virtual software FIFO, workers, source/ring and endpoint
completion replay use already known fixtures; no physical launch/cancel.
"""
from pathlib import Path
import hashlib,json,struct,sys
HERE=Path(__file__).resolve().parent;R=HERE.parent
sys.path.insert(0,str(R/'W154-LAB'))
from audit154 import Arm,S,pinned,Native,current,MOTION_TCB,depth,nodes,body,Q,BUSY,EQ,STABLE
from audit152 import prepare_mode4
from audit import q,w
from pair_evidence import examples
PINS={
'W156-LAB/evidence.json':'d8852dc1151e38d720f1be7b4df2eb5282289dc0d75f47cfbd6af22c434c8ad8',
'W74-LONG-LEASE-LAB/firmware.py':'ef984b87515fb0e1a063507778b2f58a0c7778fdd82b82ed788d7d372c296fce',
'W74-LONG-LEASE-LAB/controller_ops.py':'3cff5a56c2ec47484cae268a8c617c336813d112aed4e0ee7f6bb6744dab1aa1',
'W74-LONG-LEASE-LAB/integration71.json':'20bd0e3c1eb2f92b5928cdada2721fc825958287b41dbe548de13705ceb5c562',
'W74-LONG-LEASE-LAB/joint-phase.json':'77bc6e87dcd3ed189b7e687f98d19de42be11fc0f315255d8a5db5d06b74e7d5',
'W74-LONG-LEASE-LAB/lease.json':'e6d099f4f4f99049c4ad8f2cbd52885bb97ec151724d326c6ce9b9e9648ecdaf',
'W130-LAB/events.json':'eafb20e3c9ed3a99920b94139535b28936edefcbca5192321f04e2f9553a0e0c',
'W134-LAB/fifo.py':'7bf3c76e5d18efc2b0dd3960953f89f53e9ea8b9fb155dfd614b4daa7ad51899',
'W134-LAB/audit.json':'0be5c146e45464094887f0b989e3452afc26913656a6e082d407d471bbb24e61',
'W134-LAB/motion.json':'fa754ca24945b5f5ba6e854b18a993a5a48824eccb063b60c734c8d28ed5b2a0',
'W146-LAB/evidence.json':'3b34a3bf6874f7805909b6dde960932e47165a7fcd81025bd24c2042c34a3078',
'W154-LAB/audit154.py':'8a70f097025f960aeb8b6b81a68b5e8cbc9e40a56e32bd46e3ad9bde5ff8350c',
'W152-LAB/audit152.py':'4bfdbbce8e54f16e1b42847361277a177984a0256c98cc4309d8cec7c9d9d13e',
'W155-LAB/evidence.json':'4942c1deb343fb483a721d64c54c5a68986a51aa1f283cc43f595bb9fc8249b5',
'W149-LAB/evidence.json':'4f250b7cc23fea5785c41cb85c61f1f71aaad44ac729aa2d438822ec8a3e5066'}
def read(p):return (R/p).read_text('utf-8-sig')
def load(p):return json.loads(read(p))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def old_contract(image,stock):
 src=read('W74-LONG-LEASE-LAB/firmware.py');core=read('W74-LONG-LEASE-LAB/controller_ops.py')
 timer=src[src.index('period=b.code'):src.index('b.branch(POST')];stamp=src[src.index("sof=b.code"):src.index('b.branch(USB')];observer=src[src.index("phase=b.code"):src.index('observe=b.code')]
 arm=src[src.index("arm=b.code"):src.index("ops=['push.w")];rate=src[src.index("rate=b.code"):src.index('b.branch(RATE')]
 assert "'str r3,[r4,#68]'" in stamp and '#68'not in timer and '#68'not in observer
 assert "'tst r0,#1'" in timer and "'cmp r0,#124'" in timer and "'cmp r1,#124'" in observer
 assert "'str r1,[r4,#4]'" in timer and timer.index("'str r1,[r4,#4]'")<timer.index('measure:') and "'cmp r1,#60'" in core
 assert "'cpsid i'" in timer and "'cpsid i'" in arm
 assert "'str r0,[r4,#20]'" in rate and "'str r0,[r4,#24]'" in rate
 no_hw=timer[timer.index("'no_hw:'"):timer.index("'unlock:'")];assert '#20' in no_hw and '#24'not in no_hw
 assert "'cmp r2,r7'" in core and 'native_changed' in core
 assert 'assert D%4==0 and D+76<=M.QUEUE2+298 and D>=M.QUEUE2+106' in src and 'W60 radio queue length check' in src and 'W61 bounded read' in src
 # Compare only already-known ordinary radio queue helper bytes: W74 states
 # its storage assumption relies on W60/W61 bounded ordinary record semantics;
 # W134 is stock at those sites. No malformed input, no bounds test or patch.
 with Arm(image,layout=S.LAYOUT)as m,Arm(stock,layout=S.LAYOUT)as s:
  assert all(m.uc.mem_read(p,n)==s.uc.mem_read(p,n)for p,n in ((0x23004c6c,8),(0x23004d42,28),(0x23004d7a,2)))
 prior=load('W130-LAB/events.json')['wired'];assert any(r['injected'] and r['result'][0]==r['result'][1]for r in prior)
 return dict(raw_label_is_stored_not_consumed_by_old_timer_or_callback_predicate=True,old_seq_coherence_and_age_0_124_model_checked=True,
  old_phase_count_increment_precedes_late_counter_gate_and_actual_compare_update=True,old_global_irq_mask_on_active_timer_hook=True,
  none_of_these_are_physical_mask_duration_measurements=True,known_nonzero_native_rate_hook_clears_lease_and_owner=True,
  unavailable_mode_cancels_remaining_but_leaves_restore_debt=True,old_restore_compares_numeric_value_not_epoch=True,
  old_lease_budget_counts_timer_events_not_an_independent_wallclock=True,old_storage_relied_on_older_bounded_ring_contract_not_present_at_known_W134_sites=True,
  no_new_storage_or_permission_proposed=True,prior_W130_conditional_label_duplicate_coverage_referenced_not_replayed=True,
  prior_coverage=dict(timer=load('W74-LONG-LEASE-LAB/integration71.json'),joint=load('W74-LONG-LEASE-LAB/joint-phase.json'),lease=load('W74-LONG-LEASE-LAB/lease.json')))

def actual_provenance_collision(image):
 rows=[]
 # Native normal virtual input source→W134 motion worker→normal USB source
 # heap/FIFO→report ring→native software endpoint & driver/class completion.
 # Warm with the same 8 legitimate ordinary samples in all histories. Supply
 # known normal callback payload only; no physical sensor or timer registers.
 for x,y in ((5,-3),(-7,9)):
  histories=[];snapshots=[]
  for n in (1,9,17):
   with Arm(image,layout=S.LAYOUT)as m:
    a=Native(m,image);prepare_mode4(m,image);p=b'\xa0\xb7'+struct.pack('<hh',x,y)
    for _ in range(8):q.produce(m,p)
    for _ in range(8):current(m,MOTION_TCB,6);m.run(q.THREAD);a.drain_source()
    while m.u32(a.ep):a.finish()
    a.close();assert len(a.results)==8 and m.u32(q.Q+32)==0;a.results.clear()
    prior_depths=[]
    for _ in range(n):q.produce(m,p);prior_depths.append(m.u32(q.Q+32))
    assert prior_depths==[(i%8)+1 for i in range(n)] and m.u32(q.Q+32)==1
    current(m,MOTION_TCB,6);m.run(q.THREAD);assert m.u32(q.Q+32)==0 and len(nodes(m))==1
    a.drain_source();r=a.finish();a.close();assert len(a.results)==1 and r['payload_at_completion_boundary']==body(0,x,y).hex()
    # This is known input data-plane state only. Not proof all RAM equals.
    snap=dict(motion_header=bytes(m.uc.mem_read(q.Q,40)),motion_data=bytes(m.uc.mem_read(q.BUF,32)),motion_token=bytes(m.uc.mem_read(q.SAMPLE,6)),
     usb_report_ring=bytes(m.uc.mem_read(Q,640)),source_fifo=bytes(m.uc.mem_read(EQ,16)),stable=bytes(m.uc.mem_read(STABLE,8)),
     descriptor=r['descriptor'],completed=r['payload_at_completion_boundary'])
    snapshots.append(snap);histories.append(dict(supplied_ordinary_samples=n,native_queue_depth_history=prior_depths,
     old_purged_samples=n-1,one_normal_source_message_and_one_USB_software_completion=True,completed=r['payload_at_completion_boundary']))
  assert snapshots[0]==snapshots[1]==snapshots[2]
  rows.append(dict(synthetic_normal_motion_fixture=[x,y],histories=histories,
   compared_known_FIFO_source_USB_ring_and_stable_and_completion_all_identical=True,
   visible_field_sha256={k:hashlib.sha256(v).hexdigest()for k,v in snapshots[0].items()if isinstance(v,bytes)},
   stock_existing_purge_semantics_not_a_new_FIFO_bug=True,physical_occurrence_or_latency_not_measured=True))
 return rows

def lifetime_contract_cases():
 # Descriptive finite state expectations only; not a timer controller or a
 # prescription to write a peripheral. Based on exact old source branches.
 return [
  dict(case='mode_unavailable_no_future_timer_tick',legacy_remaining_canceled_if_guard_runs=True,legacy_restore_debt_can_remain=True,
       no_independent_wall_clock_restore_proven=True,required_evidence='explicit normal owner/cancel and verified restore before resume'),
  dict(case='nonzero_native_rate_request',legacy_lease_owner_cleared_before_original_rate_path=True,covered_by_old_native_rate_regression=True,
       unavailable_mode_without_rate_path_not_proved=True),
  dict(case='conditional_numeric_compare_reuse_after_context_change',same_numeric_compare_is_not_epoch_identity=True,
       physical_native_reentry_reusing_value_not_claimed=True,required_evidence='same active owner epoch or confirmed normal supersession; otherwise do not claim restore'),
  dict(case='late_phase_sample',old_valid_phase_count_can_rise_even_when_late_gate_refuses_correction=True,
       required_evidence='per-event eligibility and actual accepted decision/next launch separately from phase statistics'),
  dict(case='input_delivery_after_valid_phase',old_controller_has_no_source_FIFO_report_owner_or_USB_completion_link=True,
       required_evidence='known per-acquisition retained/purged/dequeued outcome, button/wheel source ownership and explicitly matched successful or uncertain completion')]

def main():
 for p,h in PINS.items():assert sha(R/p)==h,p
 im,stock=pinned();out=dict(offline=True,no_device_MMIO_or_firmware_output=True,old_known_contract=old_contract(im,stock),
  host_only_distinct_software_pair_examples=examples(),actual_W134_normal_pipeline_counterexamples=actual_provenance_collision(im),
  lifecycle_evidence_contract=lifetime_contract_cases(),conclusion='A host-only evidence validator can reject ambiguous marker and input ownership; no known current ordinary source provides complete event IDs/epoch, legal state ownership, cancel/restore and button/wheel/report correctness required to transplant old PLL. No active or executable firmware candidate.')
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()
