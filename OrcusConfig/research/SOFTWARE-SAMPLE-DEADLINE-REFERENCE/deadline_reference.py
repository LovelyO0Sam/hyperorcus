"""Advance-only ordinary sampling deadline reference. No device/firmware.

Requires genuinely source-owned, independent normal acquisition reservation of
the SAME next nominal sample. Source owns normal cadence, all actual acquisition,
lifecycle, and handoff. This planner neither alters the original timer nor
creates data or a second source/report owner.
"""
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
import hashlib
HERE=Path(__file__).resolve().parent;R=HERE.parent
PINS={
 'W159-LAB/REPORT.md':'34ac14d89d07f6f22f487f36d8b6905eb4162bb3741c283899895397883fcf70',
 'W159-LAB/evidence.json':'06d56be5017ec93b626754ddcf7f65ed5a1ac2c2b173d40ab63f1e45bc4a0de4',
 'W160-LAB/event_reference.py':'03da4c0ad0c607709fce28273fddc2355c94ce14cb791b60370fa1a8cf687a2b',
 'DOT-SAMPLE-REPORT-ATTRIBUTION/evidence.json':'638b880139b627f6e32749965e73ad5bebb9ebafbcac87ac7a06ae631eec1f23',
 'ORDINARY-INPUT-SERVICE-REFERENCE/service_reference.py':'1dca907191eb325943128cfa91c33908fd389dbb4e8d06a9567468527f2487f9',
 'PUBLIC-USB-INPUT-ADAPTER-REFERENCE/public_adapter.py':'1adc105d45b7a8d9c6c3e06a71564a9063612faa0da4150de83a0dcca6f07741',
 'PUBLIC-USB-INPUT-ADAPTER-REFERENCE/evidence.json':'456b4f263a5867f4bc93d7238570b5f4402c17e9cd03abe9052d63313b2f809a',
 'PUBLIC-USB-INPUT-ADAPTER-REFERENCE/REPORT.md':'ab8aa7b845342943cd2376208768e9ceec0cf2bb8075a38c5c0cc86e7e22edf9'}
for f,h in PINS.items():
    if hashlib.sha256((R/f).read_bytes()).hexdigest()!=h:raise RuntimeError('prior ordinary evidence changed: '+f)

def natural(*xs):
    if any(type(x)is not int or x<0 for x in xs):raise ValueError('nonnegative integral same-clock values only')

@dataclass(frozen=True)
class ClockBudget:
    # Upper bounds must be established by the source/application, not means.
    # Path includes actual decoded-data readiness and ordinary admission/
    # report preparation if the application's deadline is for submission.
    acquire_to_ready_us:int
    dispatch_jitter_us:int
    clock_uncertainty_us:int
    safety_us:int
    alarm_quantum_us:int
    grid_origin_us:int=0
    def __post_init__(self):
        natural(self.acquire_to_ready_us,self.dispatch_jitter_us,self.clock_uncertainty_us,
                self.safety_us,self.alarm_quantum_us,self.grid_origin_us)
        if self.acquire_to_ready_us==0 or self.alarm_quantum_us==0:raise ValueError('positive proven path bound and alarm quantum required')
    @property
    def total(self):
        return self.acquire_to_ready_us+self.dispatch_jitter_us+self.clock_uncertainty_us+self.safety_us

@dataclass(frozen=True)
class Slot:
    epoch:int;generation:int;ordinal:int;nominal_due_us:int
    def __post_init__(self):natural(self.epoch,self.generation,self.ordinal,self.nominal_due_us)

@dataclass(frozen=True)
class Opportunity:
    # Qualified upcoming lawful report-service deadline, not any SOF marker.
    # deadline may have independent uncertainty. Same monotonic time domain.
    epoch:int;generation:int;serial:int;observed_us:int;deadline_us:int
    valid_until_us:int;deadline_uncertainty_us:int;qualified:bool
    def __post_init__(self):
        natural(self.epoch,self.generation,self.serial,self.observed_us,self.deadline_us,
                self.valid_until_us,self.deadline_uncertainty_us)
        if type(self.qualified)is not bool:raise ValueError('explicit qualification required')
    @property
    def lower_deadline(self):return self.deadline_us-self.deadline_uncertainty_us

@dataclass(frozen=True)
class StartPermit:
    # Actual independent ordinary source MAY advance this exact nominal slot.
    # Safe start window accounts for source's own previous acquisition/spacing
    # and exclusive ownership. This is not invented from report or SOF time.
    slot:Slot;serial:int;issued_us:int;earliest_us:int;expires_us:int
    independent_same_slot_start:bool;definitive_result:bool
    def __post_init__(self):
        natural(self.serial,self.issued_us,self.earliest_us,self.expires_us)
        if not isinstance(self.slot,Slot)or type(self.independent_same_slot_start)is not bool or type(self.definitive_result)is not bool:
            raise ValueError('source-owned exact ordinary permit required')

@dataclass(frozen=True)
class Plan:
    id:int;slot:Slot;opportunity:Opportunity;permit:StartPermit
    target_us:int;latest_us:int;budget:ClockBudget;immediate:bool

@dataclass(frozen=True)
class SampleReady:
    # Actual source completion/report admission payload, opaque in scheduler.
    # Caller retains an unaccepted event; never synthesize or infer new data.
    slot:Slot;ready_us:int;payload:bytes
    def __post_init__(self):
        natural(self.ready_us)
        if not isinstance(self.slot,Slot)or type(self.payload)is not bytes:raise ValueError('actual ordinary immutable data event required')

class Decision(Enum):
    ADVANCE_PLAN='optional independent earlier start planned'
    BASELINE='delegate original source cadence'
    BASELINE_TIMELY='original nominal slot already fits conservative bound'
    BASELINE_DUE='original event already due; no delay for phase'
    NO_WINDOW='no current qualified same-epoch future service opportunity'
    NO_PERMIT='no independently proved advance capability or start window'
    BUSY='ordinary source/owner busy; no optional advance'
    NO_QUANTIZED_TIME='no legal earlier alarm after conservative quantization'
    STARTED='same logical nominal slot actually accepted early'
    CANCELED='uncommitted advance canceled; original source unchanged'
    EARLY_ALARM='not yet optional target; do not block source'
    IGNORED_ALARM='stale or already used discretionary alarm'
    ACCOUNTED='source already accepted this exact nominal slot earlier, no duplicate start'
    NOT_DUE='early nominal trigger; normal source still owns due time'
    STALE_BASELINE='stale notification of an earlier ordinal in the ordered source schedule'
    AMBIGUOUS='source violated definitive result; owner must resolve before any second start'

@dataclass
class Advanced:
    plan:Plan;started_us:int;nominal_accounted:bool=False;ready_accepted:bool=False

class Scheduler:
    """Serialized contract, not thread-safe OS timer implementation.
    No periodic timer owns maintenance/wheel here. Optional alarm only.
    Caller supplies actual now and source/owner facts each event.
    """
    def __init__(self,budget,epoch=1,generation=1):
        natural(epoch,generation)
        if not isinstance(budget,ClockBudget):raise ValueError('known upper bounds required')
        self.budget=budget;self.epoch=epoch;self.generation=generation;self.now=0
        self.pending=None;self.advanced=None;self.uncertain=None;self.last_advanced_slot=None
        self.seen_opportunity=-1;self.next_plan=0;self.last_nominal_seen=-1;self.last_ready_ordinal=-1;self._starting=False
    def advance_time(self,now):
        natural(now)
        if now<self.now:raise ValueError('same-clock dispatch order required')
        self.now=now
    def _same(self,slot):return slot.epoch==self.epoch and slot.generation==self.generation
    def _window(self,w,now):
        return (isinstance(w,Opportunity)and w.qualified and w.epoch==self.epoch and w.generation==self.generation
                and w.observed_us<=now<w.valid_until_us and now<w.lower_deadline)
    def _permit(self,p,slot,now):
        return (isinstance(p,StartPermit)and p.slot==slot and self._same(slot)and p.independent_same_slot_start
                and p.definitive_result and p.issued_us<=now<p.expires_us and p.earliest_us<p.expires_us)
    def cancel(self):
        # Cancels only uncommitted optional alarm; never source input/inflight.
        p=self.pending;self.pending=None;return p
    def consider(self,slot,w,p,now,*,source_idle,owner_accepting):
        self.advance_time(now)
        self.cancel() # new evidence re-evaluates ONLY optional pending work
        if self.uncertain is not None:return Decision.AMBIGUOUS,None
        if not self._same(slot):return Decision.BASELINE,None
        if slot.nominal_due_us<=now or slot.ordinal<=max(self.last_nominal_seen,self.last_ready_ordinal):return Decision.BASELINE_DUE,None
        if self.advanced is not None or self.last_advanced_slot==slot:return Decision.BUSY,None
        if not self._window(w,now)or w.serial<=self.seen_opportunity:return Decision.NO_WINDOW,None
        self.seen_opportunity=w.serial
        if not self._permit(p,slot,now):return Decision.NO_PERMIT,None
        if source_idle is not True or owner_accepting is not True:return Decision.BUSY,None
        # Keep ordinary cadence if this nominal sample is conservatively in time.
        if slot.nominal_due_us+self.budget.total<=w.lower_deadline:return Decision.BASELINE_TIMELY,None
        # Latest allowed earlier start; never reserve later than nominal slot,
        # permit expiry or opportunity expiry. Floor to actual supported alarm.
        latest=min(w.lower_deadline-self.budget.total,w.valid_until_us-1,
                   p.expires_us-1,slot.nominal_due_us-1)
        origin=self.budget.grid_origin_us;q=self.budget.alarm_quantum_us
        target=origin+((latest-origin)//q)*q
        earliest=max(now,p.earliest_us,origin)
        immediate=False
        if target<earliest:
            # A current real source event may launch immediately even if the alarm grid cannot.
            if earliest<=now<=latest:target=now;immediate=True
            else:return Decision.NO_QUANTIZED_TIME,None
        plan=Plan(self.next_plan,slot,w,p,target,latest,self.budget,immediate)
        self.next_plan+=1;self.pending=plan
        return Decision.ADVANCE_PLAN,plan
    def alarm(self,plan,w,p,now,*,source_idle,owner_accepting,try_advance):
        self.advance_time(now)
        if plan is None or plan is not self.pending:return Decision.IGNORED_ALARM
        if (w!=plan.opportunity or p!=plan.permit or not self._window(w,now) or not self._permit(p,plan.slot,now)
                or self.uncertain is not None or self.advanced is not None or now>=plan.slot.nominal_due_us
                or now>plan.latest_us or source_idle is not True or owner_accepting is not True):
            self.cancel();return Decision.CANCELED
        if now<plan.target_us:return Decision.EARLY_ALARM
        if now<p.earliest_us:
            self.cancel();return Decision.CANCELED
        self.cancel()
        # Exactly one decision from actual independent ordinary source method.
        # That method atomically accepts start for THIS exact nominal slot,
        # or definitively refuses without any sample or slot consumption.
        self._starting=True
        try:accepted=try_advance(plan.slot)
        except Exception:accepted=None # possible acceptance is uncertain; never re-read
        finally:self._starting=False
        if accepted is False:return Decision.CANCELED
        if accepted is not True:
            # No fallback that might start a second read after uncertain start.
            # This source did NOT meet the required definitive contract.
            self.uncertain=plan.slot;return Decision.AMBIGUOUS
        self.advanced=Advanced(plan,now);self.last_advanced_slot=plan.slot
        return Decision.STARTED
    def _clear_accounted(self):
        if self.advanced and self.advanced.nominal_accounted and self.advanced.ready_accepted:self.advanced=None
    def baseline_due(self,slot,now):
        self.advance_time(now)
        if now<slot.nominal_due_us:return Decision.NOT_DUE
        if self._same(slot):
            if slot.ordinal<self.last_nominal_seen:return Decision.STALE_BASELINE
            self.last_nominal_seen=max(self.last_nominal_seen,slot.ordinal)
        if self.pending and self.pending.slot==slot:self.cancel()
        # Original ordinary scheduler is not our responsibility. Never block
        # a normal due event merely for phase/readiness. Only suppress the
        # EXACT same slot that an authorized one-to-one advance already owns.
        if self.uncertain==slot:return Decision.AMBIGUOUS
        if self.last_advanced_slot==slot:
            if self.advanced and self.advanced.plan.slot==slot:
                self.advanced.nominal_accounted=True;self._clear_accounted()
            return Decision.ACCOUNTED
        return Decision.BASELINE
    def sample_ready(self,data,now,ordinary_handoff):
        self.advance_time(now)
        if self._starting:raise RuntimeError("source completion must be serialized after start result")
        if not isinstance(data,SampleReady)or data.ready_us>now:raise ValueError('actual available data and same monotonic clock required')
        # ALWAYS hand off an actual source data event immediately. No phase
        # check, deadline wait, discard/overwrite or second report producer.
        # Existing source/owner decides acceptance (incl. lifecycle); if it
        # refuses, original producer retains identical event, not this planner.
        if self._same(data.slot):
            self.last_ready_ordinal=max(self.last_ready_ordinal,data.slot.ordinal)
            if self.pending and self.pending.slot==data.slot:self.cancel()
        accepted=ordinary_handoff(data,now)
        if self.advanced is not None and data.slot==self.advanced.plan.slot and accepted is True:
            self.advanced.ready_accepted=True;self._clear_accounted()
        return accepted
    def change_mode(self,epoch,generation,now,*,source_drained):
        self.advance_time(now);natural(epoch,generation);self.cancel()
        if ((epoch,generation)<=(self.epoch,self.generation) or source_drained is not True
                or self.uncertain is not None or (self.advanced and not self.advanced.ready_accepted)):
            return False
        # source_drained must include exact old slot reservation reconciliation,
        # no outstanding data/unaccepted input and correct ordinary lifecycle.
        self.epoch=epoch;self.generation=generation;self.advanced=None
        self.last_advanced_slot=None;self.seen_opportunity=-1;self.last_nominal_seen=-1;self.last_ready_ordinal=-1
        return True


