"""One authorized ordinary timer, absolute-deadline software multiplexing.

Reference only for an application that actually owns its documented timer and
normal source handlers. No timer/USB/device access. No extra timing resource.
Timer expiry is just a wake hint; serialized worker uses real monotonic now.
"""
from dataclasses import dataclass,replace
from collections import deque
from pathlib import Path
import hashlib,json,sys
HERE=Path(__file__).resolve().parent;R=HERE.parent
PINS={
 'SOFTWARE-SAMPLE-DEADLINE-REFERENCE/deadline_reference.py':'f8bf1c724fc7d300e1ea39d32bd11e1a2f0abbe56efd690f0eae1f543cb81438',
 'SOFTWARE-SAMPLE-DEADLINE-REFERENCE/evidence.json':'1015cc036acb63222e6c5bdce7523e31af4cccaf381da58547aa5b4d66b981d5',
 'SOFTWARE-SAMPLE-DEADLINE-REFERENCE/REPORT.md':'f8e6397769bf64a76850cdea857d062ce74416861b1f5780a0883d2504278c94',
 'W159-LAB/evidence.json':'06d56be5017ec93b626754ddcf7f65ed5a1ac2c2b173d40ab63f1e45bc4a0de4',
 'W160-LAB/event_reference.py':'03da4c0ad0c607709fce28273fddc2355c94ce14cb791b60370fa1a8cf687a2b'}
for f,h in PINS.items():
    if hashlib.sha256((R/f).read_bytes()).hexdigest()!=h:raise RuntimeError('audited ordinary source changed: '+f)
sys.path.insert(0,str(R/'SOFTWARE-SAMPLE-DEADLINE-REFERENCE'))
from deadline_reference import ClockBudget,Slot,Opportunity,StartPermit,SampleReady,Decision,Scheduler,natural

@dataclass(frozen=True)
class TimerContract:
    # All booleans are actual application/source prerequisites, not proven
    # ORCUS capabilities. Budget bounds include wake/dispatch/rearm cost.
    authorized_and_source_owned:bool
    absolute_one_shot:bool
    actual_worker_clock:bool
    serialized_bounded_handlers:bool
    ordinary_cadence_owned:bool
    nominal_dispatch_bound_us:int
    optional_dispatch_bound_us:int
    def __post_init__(self):
        natural(self.nominal_dispatch_bound_us,self.optional_dispatch_bound_us)
        if any(type(x)is not bool for x in (self.authorized_and_source_owned,self.absolute_one_shot,self.actual_worker_clock,
                                           self.serialized_bounded_handlers,self.ordinary_cadence_owned)):
            raise ValueError('explicit source contract required')
    @property
    def supported(self):
        return all((self.authorized_and_source_owned,self.absolute_one_shot,self.actual_worker_clock,
                    self.serialized_bounded_handlers,self.ordinary_cadence_owned))

@dataclass(frozen=True)
class Cadence:
    # W159 known stable ordinary profile fixture: 115us; maintenance every 8;
    # wheel branch 0/1/3 means timing divisors 1/8/24, no guessed UI mapping.
    origin_us:int=0
    period_us:int=115
    maintenance_every:int=8
    wheel_selector:int=0
    def __post_init__(self):
        natural(self.origin_us,self.period_us,self.maintenance_every,self.wheel_selector)
        if self.period_us!=115 or self.maintenance_every!=8 or self.wheel_selector not in (0,1,3):
            raise ValueError('known ordinary stable cadence required')
    @property
    def wheel_every(self):return 1 if self.wheel_selector==0 else self.maintenance_every*self.wheel_selector
    def due(self,i):return self.origin_us+self.period_us*i

@dataclass(frozen=True)
class Arm:
    # Software one-shot arm log only; raw expiry callback is NOT a trustworthy
    # identity for this arm. It can be stale or already running.
    serial:int;due_us:int

class SingleTimerMux:
    """One hypothetical source-owned ordinary one-shot timer. Only its software
    next-expiry value is selected. Original lane scheduler/handoff semantics
    retained. All method calls run in one actual source worker, not the timer
    callback. No physical event times claimed.
    """
    def __init__(self,budget,contract,cadence=Cadence()):
        self.budget=budget;self.contract=contract;self.cadence=cadence
        self.planner=Scheduler(budget)
        grid=budget.alarm_quantum_us
        # A coarse tick only source cannot preserve exact 115us grid. Do NOT
        # round timer intervals: keep original external scheduler untouched.
        self.enabled=(contract.supported and 0<contract.nominal_dispatch_bound_us<cadence.period_us
                      and cadence.period_us%grid==0 and cadence.due(1)>=budget.grid_origin_us
                      and (cadence.due(1)-budget.grid_origin_us)%grid==0)
        self.reason=None if self.enabled else 'authorized exact ordinary absolute clock/cadence/handler contract absent'
        self.optional_enabled=self.enabled and 0<contract.optional_dispatch_bound_us<cadence.period_us
        self.optional_reason=None if self.optional_enabled else 'optional dispatch bound unavailable'
        self.i=1;self.now=cadence.origin_us
        self.arm=None;self.next_arm=0;self.arms=deque(maxlen=128) # bounded diagnostics, not actual timers
        self.worker_due_now=False
        self.original_permit=None;self.original_opportunity=None;self.clip=None
        self.events=deque(maxlen=128);self.missed={'motion':0,'maintenance':0,'wheel':0};self.overruns=0
        self._rearm()
    @property
    def slot(self):return Slot(self.planner.epoch,self.planner.generation,self.i-1,self.cadence.due(self.i))
    def _time(self,t):
        natural(t)
        if t<self.now:raise ValueError('source worker actual monotonic time required')
        self.now=t
    def _rearm(self):
        if not self.enabled:self.worker_due_now=False;return None
        due=self.cadence.due(self.i)
        p=self.planner.pending
        if p is not None:due=min(due,p.target_us)
        # If a due event is discovered by another source event, request
        # one immediate worker dispatch, NOT an in-past timer or busy loop.
        self.worker_due_now=due<=self.now
        if self.worker_due_now:self.arm=None;return None
        if self.arm is not None and self.arm.due_us==due:return self.arm
        self.arm=Arm(self.next_arm,due);self.next_arm+=1;self.arms.append(self.arm)
        return self.arm
    def _cancel(self):
        self.planner.cancel();self.original_permit=None;self.original_opportunity=None;self.clip=None
    def offer_plan(self,w,p,now,*,source_idle,owner_accepting):
        self._time(now)
        if not self.optional_enabled:
            self._cancel();self._rearm();return Decision.BASELINE,None
        if not isinstance(p,StartPermit):
            d,a=self.planner.consider(self.slot,w,p,now,source_idle=source_idle,owner_accepting=owner_accepting)
        else:
            # Further restrict a REAL existing permit: optional motion
            # launch/record/rearm worker must return before next fixed lane.
            # This is a stronger constraint, not a new source permission.
            expire=min(p.expires_us,self.slot.nominal_due_us-self.contract.optional_dispatch_bound_us+1)
            clip=replace(p,expires_us=max(0,expire))
            d,a=self.planner.consider(self.slot,w,clip,now,source_idle=source_idle,owner_accepting=owner_accepting)
            if a is not None:
                self.original_permit=p;self.original_opportunity=w;self.clip=clip
        if a is None:self._cancel()
        # If an actual ordinary event is already due, worker must service
        # immediately. An immediate optional plan is also serviced in worker
        # now, never queued in a timer with a fake past deadline.
        self._rearm()
        return d,a
    def _log(self,kind,i,now,detail='normal'):
        self.events.append(dict(kind=kind,ordinal=i,nominal_us=self.cadence.due(i),actual_worker_us=now,detail=detail))
    def _ordinary_motion(self,i,now,source):
        slot=Slot(self.planner.epoch,self.planner.generation,i-1,self.cadence.due(i))
        d=self.planner.baseline_due(slot,now)
        if d is Decision.ACCOUNTED:self._log('motion_accounted',i,now,'same ordinal already accepted early')
        elif d is Decision.AMBIGUOUS:self._log('motion_unresolved',i,now,'source must resolve; no duplicate capture')
        elif d is Decision.BASELINE:
            source.motion(slot,now) # normal source decides busy/refusal; never skip maintenance
            self._log('motion',i,now)
        else:raise RuntimeError('unexpected normal due result '+d.value)
    def _ordinary_lane(self,kind,i,now,source):
        (source.maintenance if kind=='maintenance' else source.wheel)(i,now)
        self._log(kind,i,now)
    def _baseline(self,now,source):
        lo=self.i;hi=(now-self.cadence.origin_us)//self.cadence.period_us
        assert hi>=lo
        self._cancel()
        if hi==lo:
            # Actual W159 known ordinary order at one due event.
            self._ordinary_motion(lo,now,source)
            if lo%self.cadence.maintenance_every==0:self._ordinary_lane('maintenance',lo,now,source)
            if lo%self.cadence.wheel_every==0:self._ordinary_lane('wheel',lo,now,source)
        else:
            # Source-owned conservative late policy: no fake historical scans
            # under delayed worker. Record every missed nominal opportunity.
            # Execute latest due per lane at most once, in nominal/ordinary order.
            # Explicitly stop optional sync; missed opportunities are NOT
            # guaranteed recoverable data, not equivalent to real ORCUS loss.
            self.overruns+=1;self.optional_enabled=False;self.optional_reason='normal worker overran fixed cadence'
            missing=hi-lo
            prev=self.planner.last_advanced_slot
            if prev and prev.epoch==self.planner.epoch and prev.generation==self.planner.generation and lo<=prev.ordinal+1<hi:
                d=self.planner.baseline_due(prev,now)
                if d is Decision.ACCOUNTED:
                    self._log('motion_accounted',prev.ordinal+1,now,'already accepted early; not a missed capture')
                    missing-=1
            self.missed['motion']+=missing
            work=[(hi,0,'motion')]
            for priority,k,div in ((1,'maintenance',self.cadence.maintenance_every),(2,'wheel',self.cadence.wheel_every)):
                count=hi//div-(lo-1)//div
                if count:
                    self.missed[k]+=count-1;work.append(((hi//div)*div,priority,k))
            for i,_,k in sorted(work):
                if k=='motion':self._ordinary_motion(i,now,source)
                else:self._ordinary_lane(k,i,now,source)
        self.i=hi+1
    def wake(self,now,source,*,fresh_opportunity=None,fresh_permit=None,source_idle=True,owner_accepting=True,hint=None):
        """A timer/worker wake. hint is ignored (e.g. stale expired arm).
        Reads actual supplied worker now, not timer's scheduled timestamp.
        Recomputes one absolute minimum after doing all exactly due lanes.
        """
        self._time(now)
        if not self.enabled:return Decision.BASELINE
        # One-shot state is rearmed to current minimum, even after an early
        # old hint. Raw event carries no trusted arm serial; no action solely
        # because it fired. The actual application serializes/coalesces wakes.
        self.arm=None;self.worker_due_now=False;decision=Decision.BASELINE
        if self.cadence.due(self.i)<=now:
            self._baseline(now,source)
        else:
            a=self.planner.pending
            if a is not None and a.target_us<=now:
                # Cannot trust original source permit if a newer/missing one
                # has arrived. Clipped permit is only a stronger local bound.
                if fresh_opportunity!=self.original_opportunity or fresh_permit!=self.original_permit:
                    self._cancel();decision=Decision.CANCELED
                else:
                    p=self.clip
                    decision=self.planner.alarm(a,fresh_opportunity,p,now,source_idle=source_idle,
                                      owner_accepting=owner_accepting,try_advance=lambda slot:source.advance(slot,now))
                    if decision is Decision.STARTED:self._log('advance',a.slot.ordinal+1,now,'same source slot')
                    if decision is Decision.AMBIGUOUS:
                        self.optional_enabled=False;self.optional_reason='source violated definitive advance result'
                    if self.planner.pending is None:self.original_permit=None;self.original_opportunity=None;self.clip=None
        self._rearm();return decision
    def sample_ready(self,data,now,source):
        self._time(now)
        # Even an overrun, invalid phase or canceled plan never gates real input.
        result=self.planner.sample_ready(data,now,source.handoff)
        if self.planner.pending is None:self.original_permit=None;self.original_opportunity=None;self.clip=None
        self._rearm();return result
    def mode_change(self,epoch,generation,now,*,source_drained):
        self._time(now);self._cancel()
        changed=self.planner.change_mode(epoch,generation,now,source_drained=source_drained)
        # No change of the fixed original cadence grid or selector, and no
        # automatic re-enable after actual timing/ownership error.
        self._rearm()
        return changed

