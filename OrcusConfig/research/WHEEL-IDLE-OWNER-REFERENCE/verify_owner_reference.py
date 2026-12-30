"""Focused source-level contract tests, NOT an executable firmware candidate."""
from pathlib import Path
import sys,json,hashlib
from owner_reference import OrdinaryOwner,OrdinaryEvent as E,Submit as S,Intake as I
HERE=Path(__file__).resolve().parent;R=HERE.parent
PINS={
 'W160-LAB/event_reference.py':'03da4c0ad0c607709fce28273fddc2355c94ce14cb791b60370fa1a8cf687a2b',
 'STOCK-WHEEL-IDLE-DETAIL/evidence.json':'6c7be6126201ce37dd3414493e819d2476e18f83658698622599dd1797fd0221',
 'STOCK-WHEEL-FUNCTION-DETAIL/evidence.json':'6b02bf1bd0cb6d0686734705b61595b1d38fe94e69cd93bc8d2e79516d1c92e0',
 'W151-LAB/evidence.json':'ec2e7f2865790c447577815304ef503f7935800c87bfcd8668b2f90439258ec8',
 'W152-LAB/evidence.json':'d4b56fadaedf3da7ddb3744c48e4f0a2dc7ced00aca9bf77b1b8c9a0df7b998b',
 'W154-LAB/evidence.json':'d0c8ea6d54eb942d65b032c15561269a6582c1fd9b492c4c4e407df529abf681',
 'W155-LAB/evidence.json':'4942c1deb343fb483a721d64c54c5a68986a51aa1f283cc43f595bb9fc8249b5',
 'W150-LAB/evidence.json':'1b3d80bdee86a78e1afb756e617b25c19cec2a42147e0f9251825ba14881a4fb'}
def wheel(i,d,e=1):return E(e,i,'wheel',wheel=d)
def motion(i,x=0,y=0,e=1):return E(e,i,'motion',x=x,y=y)
def button(i,mask,e=1):return E(e,i,'buttons',buttons=mask)
def done(o):return o.snapshot()['completed']
def attempt_times(o):return [a[0]for a in o.transport.attempts]
def terminal(o,epoch,report,status,t,ready=None):
 return o.terminal(epoch,report,o.transport.inflight_attempt,status,t,ready)
def source_evidence():
 for p,h in PINS.items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
 z=json.loads((R/'STOCK-WHEEL-IDLE-DETAIL/evidence.json').read_text(encoding='utf-8-sig'))
 a=z['native_per_image'];assert z['stock_W134_identical'] and len(a)==8
 assert all(r['last_idle_state']['decoded_motion_count']==0 and abs(r['last_idle_state']['pending_wheel'])==2 and
   r['recovery_control']['first_callback_releases_retained_wheel_once']for r in a)
 # The known original normal API limitations are pinned prior research, not
 # claimed as newly tested on this source-reference adapter.
 return dict(prior_native_scenarios=8,source_pins=PINS,existing_original_no_callback_wheel_retention_confirmed=True)

def idle_immediate():
 o=OrdinaryOwner()
 assert o.ready(1,1,10)
 assert o.intake(wheel(0,1),11)==I.ACCEPTED
 assert attempt_times(o)==[11]
 assert terminal(o,1,0,'delivered',12)
 assert o.intake(motion(1),500)==I.ACCEPTED and attempt_times(o)==[11]
 # No phase marker or motion callback waiting required for either direction.
 assert o.ready(1,2,501) and o.intake(wheel(2,-1),502)==I.ACCEPTED
 assert terminal(o,1,1,'delivered',503)
 assert o.intake(motion(3),1000)==I.ACCEPTED
 assert done(o)==[(0,0,0,0,1),(1,0,0,0,-1)] and attempt_times(o)==[11,502]
 return dict(name='idle_wheel_attempt_at_real_ready_input_not_first_future_motion',state=o.snapshot())

def fifo_and_backpressure():
 o=OrdinaryOwner(3)
 assert o.ready(1,1,1)
 assert o.intake(button(0,1),2)==I.ACCEPTED
 assert o.intake(wheel(1,1),3)==I.ACCEPTED
 assert o.intake(wheel(1,1),3)==I.DUPLICATE
 assert o.intake(motion(2,32767,-32768),4)==I.ACCEPTED
 assert o.intake(button(3,0),5)==I.BACKPRESSURE and o.buttons==1
 assert o.intake(wheel(4,-1),6)==I.ORDER
 assert o.intake(motion(3,1,0),6)==I.CONFLICT
 assert terminal(o,1,0,'delivered',7,2)
 assert o.intake(button(3,0),8)==I.ACCEPTED and o.buttons==0
 assert o.intake(wheel(4,-1),8)==I.BACKPRESSURE
 assert terminal(o,1,1,'delivered',9,3)
 assert o.intake(wheel(4,-1),10)==I.ACCEPTED
 assert terminal(o,1,2,'delivered',11,4)
 assert terminal(o,1,3,'delivered',12,5)
 assert terminal(o,1,4,'delivered',13)
 assert done(o)==[(0,1,0,0,0),(1,1,0,0,1),(2,1,32767,-32768,0),(3,0,0,0,0),(4,0,0,0,-1)]
 assert not o.transport.queue and o.next_input==5
 return dict(name='ordered_button_snapshots_signed_wheel_no_overwrite_on_full_source_retention',state=o.snapshot())

def explicit_rejection():
 o=OrdinaryOwner()
 assert o.ready(1,1,1)
 assert o.intake(wheel(0,1),2,S.REJECTED)==I.ACCEPTED
 assert o.intake(wheel(0,1),2)==I.DUPLICATE
 assert o.intake(motion(1),3)==I.ACCEPTED
 assert not o.ready(1,1,4) and attempt_times(o)==[2]
 assert o.ready(1,2,5)
 old_attempt=o.transport.inflight_attempt
 assert terminal(o,1,0,'not-delivered',6)
 assert not o.ready(1,2,6)
 assert o.ready(1,3,7)
 assert o.transport.inflight_attempt!=old_attempt
 # A delayed duplicate terminal from the old *attempt* has same report ID.
 # It cannot consume or retry the current same-head new attempt.
 assert not o.terminal(1,0,old_attempt,'delivered',7)
 assert not o.terminal(1,0,old_attempt,'not-delivered',7)
 assert terminal(o,1,0,'delivered',8)
 assert done(o)==[(0,0,0,0,1)] and attempt_times(o)==[2,5,7]
 return dict(name='rejected_submit_and_known_not_delivered_terminal_retry_exact_head_only_on_fresh_ready',state=o.snapshot())

def uncertain(initial_unknown):
 o=OrdinaryOwner()
 assert o.ready(1,1,1)
 assert o.intake(wheel(0,1),2,S.UNKNOWN if initial_unknown else S.ACCEPTED)==I.ACCEPTED
 if not initial_unknown:assert not terminal(o,1,0,'unknown',3)
 assert o.transport.terminal_unknown
 assert o.intake(wheel(1,-1),4)==I.ACCEPTED
 assert not o.ready(1,2,5)
 assert not terminal(o,1,1,'delivered',6,3)
 assert not terminal(o,1,0,'unknown',7)
 assert terminal(o,1,0,'delivered',8,2) # the rejected/observed serial is stale
 assert attempt_times(o)==[2] and not o.ready(1,2,9)
 assert o.ready(1,3,10)
 assert terminal(o,1,1,'delivered',11)
 assert done(o)==[(0,0,0,0,1),(1,0,0,0,-1)]
 return dict(name='ambiguous_submit'if initial_unknown else 'ambiguous_terminal',state=o.snapshot())

def controlled_transition():
 o=OrdinaryOwner()
 assert o.ready(1,1,1)
 assert o.intake(wheel(0,1),2)==I.ACCEPTED
 assert o.intake(wheel(1,-1),3)==I.ACCEPTED
 assert not o.begin_transition(4,False)
 assert o.begin_transition(4,True)
 assert not o.finish_transition(2,4,True,True)
 assert terminal(o,1,0,'delivered',5,2)
 assert terminal(o,1,1,'delivered',6)
 assert o.finish_transition(2,7,True,True)
 assert not o.ready(1,3,8) and not terminal(o,1,1,'delivered',8)
 assert o.ready(2,0,9)
 assert o.intake(wheel(0,1,e=2),10)==I.ACCEPTED
 assert terminal(o,2,2,'delivered',11)
 assert done(o)==[(0,0,0,0,1),(1,0,0,0,-1),(2,0,0,0,1)]
 return dict(name='drained_neutral_quiescent_epoch_change_rejects_stale_ready_terminal',state=o.snapshot())

def transition_late_input():
 o=OrdinaryOwner()
 assert o.begin_transition(1,True)
 # An ordinary producer observes a late event despite the quiescent request.
 # Source retains it. Never silently complete the transition and lose it.
 event=wheel(0,1)
 assert o.intake(event,2)==I.CLOSED
 assert not o.finish_transition(2,2,True,True)
 assert o.cancel_transition(3)
 assert o.ready(1,1,4) and o.intake(event,5)==I.ACCEPTED
 assert terminal(o,1,0,'delivered',6)
 assert o.intake(button(1,1),7)==I.ACCEPTED
 assert not o.begin_transition(8,True) # held logical button, no invented release
 assert o.ready(1,2,9)
 assert terminal(o,1,1,'delivered',10,3)
 assert o.intake(button(2,0),11)==I.ACCEPTED
 assert terminal(o,1,2,'delivered',12)
 assert o.begin_transition(13,True)
 assert not o.finish_transition(2,14,True,False) # need authoritative neutral
 assert o.finish_transition(2,15,True,True)
 return dict(name='late_source_event_retained_and_requested_transition_can_be_reopened_held_button_blocks',state=o.snapshot())

def abrupt_unknown():
 o=OrdinaryOwner()
 assert o.ready(1,1,1)
 assert o.intake(wheel(0,1),2)==I.ACCEPTED
 assert o.intake(wheel(1,-1),3)==I.ACCEPTED
 o.interrupt(4)
 snap=o.snapshot()
 assert not o.ready(1,2,5)
 assert not terminal(o,1,0,'unknown',6)
 assert not o.finish_transition(2,7,True,True)
 assert o.snapshot()['queued_report_ids']==snap['queued_report_ids']==[0,1]
 assert attempt_times(o)==[2] and not done(o)
 # Even definitive not-delivered after stop must not force an unverified
 # carry into another connection. Explicit original lifecycle policy missing.
 assert terminal(o,1,0,'not-delivered',8)
 assert not o.finish_transition(2,9,True,True) and attempt_times(o)==[2]
 return dict(name='abrupt_disconnect_retains_unresolved_owner_without_invented_retry_or_epoch',state=o.snapshot())

def independent_maintenance():
 o=OrdinaryOwner()
 assert o.phase_hint(1,1,0,0)
 assert not o.phase_hint(1,3,125,125)
 assert o.tick('wheel',125)
 assert o.intake(wheel(0,1),130)==I.ACCEPTED
 assert o.tick('maintenance',920)
 assert not o.transport.attempts # elapsed time doesn't imply transport ready
 assert o.ready(1,1,921)
 assert attempt_times(o)==[921]
 assert terminal(o,1,0,'delivered',922)
 assert o.transport.ticklog==[('wheel',115,125),('maintenance',920,920)]
 return dict(name='missing_phase_and_maintenance_do_not_gate_or_fabricate_transport_readiness',state=o.snapshot(),
  actual_reference_cadence_log=o.transport.ticklog)
def ready_withdrawn():
 o=OrdinaryOwner()
 assert o.ready(1,1,1)
 assert o.revoke_ready(1,2,2)
 assert o.intake(wheel(0,1),3)==I.ACCEPTED and not o.transport.attempts
 assert not o.ready(1,1,4) and not o.ready(1,2,4)
 assert o.ready(1,3,5) and attempt_times(o)==[5]
 assert terminal(o,1,0,'delivered',6)
 return dict(name='qualified_ready_withdrawal_keeps_event_and_rejects_old_credit',state=o.snapshot())
def main():
 ev=source_evidence()
 rows=[idle_immediate(),fifo_and_backpressure(),explicit_rejection(),uncertain(True),uncertain(False),
       controlled_transition(),transition_late_input(),abrupt_unknown(),independent_maintenance(),ready_withdrawn()]
 print(json.dumps(dict(source_level_reference_only=True,no_firmware_or_device_operations=True,
  prior_native_evidence=ev,reference_cases=rows,actual_ORCUS_adapter_contract_not_proven=True,
  measured_physical_latency=False),indent=2,sort_keys=True))
if __name__=='__main__':main()

