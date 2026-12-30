"""Host-side arithmetic/reference acceptance only, NO scheduling or device code.
Deadlines are illustrative 125-us software opportunities, not physical SOFs.
The actual W134 adapter remains unavailable. No samples are selected/dropped,
retransmitted or reordered by this audit, and no real configuration is changed.
"""
from math import lcm
from statistics import mean

def ages(period,ready_bound,guard,phase):
 # Latest mathematically available launch before a cutoff. This is a freshness
 # potential, not choosing a report from the ordinary ordered input queue.
 cycle=lcm(period,125);a=[]
 for deadline in range(0,cycle,125):
  cutoff=deadline-guard
  launch=phase+(cutoff-ready_bound-phase)//period*period
  assert launch+ready_bound<=cutoff<launch+period+ready_bound
  a.append(deadline-launch)
 return dict(cycle_us=cycle,opportunities=len(a),min_us=min(a),mean_us=mean(a),max_us=max(a),per_opportunity_age_us=a)

class AcceptanceModel:
 """An *observer* of hypothetical ordinary safe-adapter events, not actuator.
 Does nothing to source/report ownership. Real W134 lacks this contract.
 None of these labels claim physical acquisition or consumer ownership.
 """
 def __init__(self,supported=False,window=125,budget=20,guard=5):
  assert 0<guard and 0<budget and budget+guard<window
  self.supported=supported;self.window=window;self.budget=budget;self.guard=guard
  self.epoch=0;self.active=False;self.last=None;self.plan=None;self.owned=None
  self.ready_time=None;self.launch_time=None;self.phase_valid=False
 def transition(self,epoch,active):
  self.epoch=epoch;self.active=active;self.last=None;self.plan=None;self.phase_valid=False
  # Do not discard, overwrite or claim release of an already-started owner.
 def observe_marker(self,epoch,serial,stamp,now,qualified=True):
  # Default fallback is immediate nominal existing service, never wait to lock.
  if not self.supported or not self.active or epoch!=self.epoch or not qualified:
   self.plan=None;self.last=None;self.phase_valid=False;return None
  old=self.last;self.last=(serial,stamp)
  if old is None:return None
  if serial!=old[0]+1 or stamp-old[1]!=self.window:
   self.plan=None;self.last=None;self.phase_valid=False;return None
  if self.owned is not None or self.plan is not None:
   self.plan=None;return None
  deadline=stamp+self.window;start=deadline-self.budget-self.guard
  if now>start:return None
  self.plan=(epoch,serial,start,deadline)
  return self.plan
 def observe_launch(self,ticket,t):
  if not self.active or ticket!=self.plan or self.owned is not None or ticket is None:return False
  self.plan=None
  self.owned=ticket;self.ready_time=None;self.launch_time=t;self.phase_valid=(t==ticket[2]);return self.phase_valid
 def observe_ready(self,ticket,t):
  if ticket!=self.owned or ticket is None or self.ready_time is not None or t<self.launch_time:return 'unqualified'
  self.ready_time=t
  if ticket[0]!=self.epoch or not self.active:return 'old-owner-remains-ordinary'
  if not self.phase_valid:return 'phase-unqualified-existing-owner'
  if t>ticket[3]:return 'missed-planned-opportunity'
  if t>ticket[3]-self.guard:return 'late-guard-unqualified'
  return 'readiness-met-not-delivery'
 def observe_completion(self,ticket,terminal,ordinary_ownership_verified):
  # Failed work remains with its ordinary owner. Do not ask for retries.
  if ticket!=self.owned or ticket is None or not terminal or not ordinary_ownership_verified:return False
  self.owned=None;self.ready_time=None;self.launch_time=None;self.phase_valid=False;return True

def audit_deadlines():
 mathematics=[]
 for ready,guard in ((10,5),(20,5),(40,5),(60,10)):
  base=ages(115,ready,guard,0);ideal=ages(125,ready,guard,-ready-guard)
  assert base['opportunities']==23 and ideal['opportunities']==1
  assert ideal['min_us']==ideal['max_us']==ready+guard
  assert base['mean_us']>=ideal['mean_us']+50
  mathematics.append(dict(illustrative_launch_to_ready_bound_us=ready,illustrative_guard_us=guard,
    free_running_nominal_115=base,hypothetical_one_to_one_125=ideal,
    mathematical_available_freshness_mean_headroom_us=base['mean_us']-ideal['mean_us'],
    no_backlog_or_rejection_assumption=True))
 cases=[]
 def scene(name):cases.append(name)
 def make(supported=True):
  x=AcceptanceModel(supported);x.transition(1,True);assert x.observe_marker(1,1,0,0)is None;return x
 def plan(x):
  p=x.observe_marker(1,2,125,125);assert p==(1,2,225,250);return p
 x=make(False);assert x.observe_marker(1,2,125,125)is None;scene('unsupported_real_W134_adapter_keeps_native_fallback')
 x=make();p=plan(x);assert x.observe_launch(p,225);assert x.observe_ready(p,245)=='readiness-met-not-delivery';assert x.observe_completion(p,True,True);assert not x.observe_completion(p,True,True);scene('qualified_hypothetical_readiness_and_exactly_once_owner_retirement')
 x=make();p=plan(x);assert x.observe_launch(p,225);assert x.observe_ready(p,248)=='late-guard-unqualified';assert x.observe_completion(p,False,True)==False;assert x.owned==p;assert x.observe_marker(1,3,250,250)is None;scene('guard_miss_or_rejection_does_not_drop_or_retry')
 x=make();p=plan(x);assert x.observe_launch(p,225);assert x.observe_ready(p,251)=='missed-planned-opportunity';assert x.observe_completion(p,True,True);scene('late_ready_cannot_claim_original_slot')
 x=make();p=plan(x);assert not x.observe_launch(p,226);assert x.owned==p;assert x.observe_ready(p,246)=='phase-unqualified-existing-owner';assert x.observe_completion(p,True,True);scene('late_launch_not_valid_phase_evidence_but_keeps_owner')
 x=make();assert x.observe_marker(1,2,125,226)is None;assert x.plan is None;scene('expired_plan_no_wait')
 x=make();p=plan(x);assert x.observe_marker(1,2,125,126)is None;assert x.plan is None;assert not x.observe_launch(p,225);scene('duplicate_marker_revokes_unstarted_plan')
 x=make();assert x.observe_marker(1,3,250,250)is None;assert x.last is None;assert x.observe_marker(1,4,375,375)is None;assert x.observe_marker(1,5,500,500)is not None;scene('marker_loss_reacquire_two_fresh_markers')
 x=make();p=plan(x);x.transition(2,False);assert not x.observe_launch(p,225);assert x.observe_marker(2,1,250,250)is None;scene('stop_mode_change_revokes_only_unstarted_plan')
 x=make();p=plan(x);assert x.observe_launch(p,225);x.transition(2,False);assert x.owned==p;assert x.observe_ready(p,245)=='old-owner-remains-ordinary';x.transition(3,True);assert x.observe_marker(3,1,250,250)is None;assert x.observe_marker(3,2,375,375)is None;assert not x.observe_completion((3,1,225,250),True,True);assert not x.observe_completion(p,True,False);assert x.observe_completion(p,True,True);assert x.observe_marker(3,3,500,500)is not None;scene('old_owner_blocks_new_epoch_until_real_terminal_contract')
 x=make();x.transition(2,False);assert x.observe_marker(2,2,125,125)is None;x.transition(3,True);assert x.observe_marker(3,3,250,250)is None;assert x.observe_marker(3,4,375,375)is not None;scene('idle_wake_immediate_fallback_then_reacquire')
 x=make();p=plan(x);assert x.observe_launch(p,225);assert x.observe_marker(1,2,125,235)is None;assert x.owned==p;assert x.observe_ready(p,245)=='phase-unqualified-existing-owner';assert x.observe_ready(p,245)=='unqualified';scene('duplicate_marker_after_launch_invalidates_phase_but_cannot_duplicate_or_clear_owner')
 x=make();assert x.observe_marker(1,2,125,125,qualified=False)is None;assert x.last is None;scene('missing_marker_provenance_no_plan')
 return dict(model_only=True,no_device_adapter=True,physical_measurement=False,not_a_report_selection_or_cadence_algorithm=True,
  availability_not_delivery=True,software_opportunity_period_us=125,nominal_no_lock_source_model_us=115,
  theoretical_mathematics=mathematics,illustrative_late_bound=dict(launch_us=225,original_opportunity_us=250,
   ready_us=251,next_opportunity_us=375,one_cycle_additional_opportunity_wait_us=125,
   next_service_conditional_on_no_backlog_and_ordinary_owner_acceptance=True),reference_acceptance_tests=len(cases),cases=cases)

