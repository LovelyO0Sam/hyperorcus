"""Unified ordinary report service reference. No device or physical adapter.

Reuses W160/OrdinaryOwner/QualifiedTransport for the actual single queue,
readiness, precise attempts, terminal and lifecycle. Adds one ingress planner
for immutable already-accepted 8-byte records and ordinary logical inputs; one
rate-generation service gate reuses the receiver reference's known divisors.
All methods run serially in one event loop. The supplied Submit enum is the
fixture/adapter's definitive or ambiguous result, not a real send operation.
"""
from collections import deque
from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
from pathlib import Path
import struct,sys
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;R=HERE.parent
PINS={
 'W160-LAB/event_reference.py':'03da4c0ad0c607709fce28273fddc2355c94ce14cb791b60370fa1a8cf687a2b',
 'WHEEL-IDLE-OWNER-REFERENCE/owner_reference.py':'43f1ea200d68a6ba169c232bb67b4a561aa5491f1ac9710adf486433a5a4eb99',
 'RECEIVER-RATE-TRANSITION-REFERENCE/rate_transition.py':'2d568876317bd51ff05bbba24117fe384cbe934c8c767a340a13ee0f7b1355e2',
 'ORDINARY-REPORT-LAB/owner_contract.py':'4a1b42315c5915c88ff903d52527f4a74f86ec0662f9423c82d5fe4af100e3bc',
}
for p,h in PINS.items():
    if sha256((R/p).read_bytes()).hexdigest()!=h:raise RuntimeError(f'Audited sibling source changed: {p}')
sys.path.insert(0,str(R/'WHEEL-IDLE-OWNER-REFERENCE'))
sys.path.insert(0,str(R/'RECEIVER-RATE-TRANSITION-REFERENCE'))
from owner_reference import OrdinaryOwner,QualifiedTransport,OrdinaryEvent,Submit,Intake
from rate_transition import DIVISORS  # reuse known receiver schedule; NOT its separate owner instance

_FMT=struct.Struct('<BbhhBB')
assert _FMT.size==8

def _fields(payload):
    if type(payload) is not bytes or len(payload)!=8:raise ValueError('immutable ordinary 8-byte report required')
    f=_FMT.unpack(payload)
    if f[0]>31:raise ValueError('only prior known ordinary five-button mask accepted in this reference')
    return f

@dataclass(frozen=True)
class AcceptedEightByte:
    """A downstream ordinary record already qualified by caller, not a raw
    USB packet parser. Never submit both this and its originating motion/wheel
    or button event. Same common serialized ordinal domain as OrdinaryEvent.
    Last two bytes are opaque preserved bytes; no behavior assigned to them.
    """
    epoch:int;ordinal:int;payload:bytes
    def __post_init__(self):
        if type(self.epoch)is not int or self.epoch<=0 or type(self.ordinal)is not int or self.ordinal<0:raise ValueError('ordinary source identity required')
        _fields(self.payload)

@dataclass(frozen=True)
class WireReport:
    seq:int;payload:bytes
    def __post_init__(self):
        if type(self.seq)is not int or self.seq<0:raise ValueError('ordinary report identity required')
        _fields(self.payload)
    @property
    def buttons(self):return _fields(self.payload)[0]
    @property
    def wheel(self):return _fields(self.payload)[1]
    @property
    def x(self):return _fields(self.payload)[2]
    @property
    def y(self):return _fields(self.payload)[3]

@dataclass(frozen=True)
class Token:
    epoch:int;report:int;attempt:int

@dataclass(frozen=True)
class AttemptNotice:
    token:Token;payload:bytes;time:int;outcome:Submit
    def record(self):return dict(epoch=self.token.epoch,report=self.token.report,attempt=self.token.attempt,payload=self.payload.hex(),time=self.time,outcome=self.outcome.value)

class WireTransport(QualifiedTransport):
    """Do not implement a second transport/owner. Observe the existing exact
    single-owner attempt, recording its immutable 8 bytes. Diagnostics bounded;
    loss of trace history is not report loss. No actual transport is invoked.
    """
    def __init__(self,capacity,diagnostic_capacity):
        super().__init__(capacity)
        self.attempts=deque(maxlen=diagnostic_capacity)
        self.completed=deque(maxlen=diagnostic_capacity)
        self.trace=deque(maxlen=diagnostic_capacity)
        self.ticklog=deque(maxlen=diagnostic_capacity)
        self.notices=deque(maxlen=diagnostic_capacity)
    def _attempt(self,adapter_accept):
        before=self.next_attempt
        report=self.queue[0]if self.queue else None
        result=super()._attempt(adapter_accept)
        if self.next_attempt!=before:
            assert self.next_attempt==before+1 and isinstance(report,WireReport)
            self.notices.append(AttemptNotice(Token(self.epoch,report.seq,before),report.payload,self.now,adapter_accept))
        return result

class UnifiedOwner(OrdinaryOwner):
    """The sole ingress variation of the existing ordinary owner. Reuse its
    transport/ready/terminal/lifecycle methods unchanged. Generalize the small
    ingress planner and admission check once for BOTH logical and wire reports;
    neither path has a separate ring, send path or button state.
    """
    def __init__(self,capacity,diagnostic_capacity):
        super().__init__(capacity)
        # Replace unused base fixture before any event; only this one owner is
        # live, no copy of old state or second queue/transition owner.
        self.transport=WireTransport(capacity,diagnostic_capacity)
    def _plan(self,event):
        if isinstance(event,AcceptedEightByte):
            # Already accepted ordinary record is never coalesced/dropped even
            # if fields are zero. Preserve all eight bytes exactly.
            return _fields(event.payload)[0],event.payload
        assert isinstance(event,OrdinaryEvent)
        next_buttons=self.buttons if event.kind!='buttons' else event.buttons
        needs_report=(event.kind=='wheel' or event.kind=='motion' and bool(event.x or event.y)
                      or event.kind=='buttons' and next_buttons!=self.buttons)
        payload=_FMT.pack(next_buttons,event.wheel,event.x,event.y,0,0)if needs_report else None
        return next_buttons,payload
    def intake(self,event,t,outcome=Submit.ACCEPTED):
        # One admission gate for source ordinals across the two input types;
        # extends WHEEL-IDLE-OWNER's exact retention/duplicate semantics.
        if not isinstance(event,(OrdinaryEvent,AcceptedEightByte))or not isinstance(outcome,Submit):raise ValueError('ordinary event/outcome required')
        s=self.transport;s.advance(t)
        if event.epoch!=self.epoch:return Intake.STALE
        if event.ordinal<self.next_input:return Intake.DUPLICATE if event==self.last_accepted else Intake.STALE
        if event.ordinal>self.next_input:return Intake.ORDER
        if self.blocked is not None and event!=self.blocked:return Intake.CONFLICT
        if self.closing or not s.active:
            self.blocked=event;return Intake.CLOSED
        buttons,payload=self._plan(event)
        if payload is not None and not s.publish(WireReport(s.next_seq,payload),t,adapter_accept=outcome):
            self.blocked=event;return Intake.BACKPRESSURE
        self.buttons=buttons;self.last_accepted=event;self.next_input+=1;self.blocked=None
        return Intake.ACCEPTED
    def reset_ready_domain(self):
        # Called ONLY by the serialized generation owner, after old events
        # have been logically invalidated. Never changes any report/attempt.
        self.seen_ready=-1;self.transport.ready_seq=-1;self.transport.ready=False
        self.transport.phase_serial=None;self.transport.deadline=None

class ServiceResult(Enum):
    IGNORED='stale, invalid kind or duplicate service event'
    DIVIDED='qualified software slot not yet due'
    UNREADY='due opportunity unavailable or revoked'
    EMPTY='empty low-rate opportunity consumed'
    CREDIT='direct ready while empty; one credit until valid revocation/intake'
    BUSY='one in-flight or unresolved owner; no attempt'
    ATTEMPT='one ordinary head attempt'

@dataclass(frozen=True)
class Opportunity:
    epoch:int;generation:int;serial:int;kind:str;ready:bool
    def __post_init__(self):
        if any(type(x)is not int or x<0 for x in(self.epoch,self.generation,self.serial)):raise ValueError('ordinary service identity required')
        if type(self.ready)is not bool:raise ValueError('ready must be explicitly qualified bool')

class OrdinaryInputService:
    """Bounded ordinary source service reference, one serialized owner.

    Shared rate set is verified receiver transition model's 1/2/4/8K. 500Hz
    wired UI support does not prove a common receiver cadence, so not added.
    Rate changes must represent verified effective settings (caller evidence),
    not a request echoed by configuration. Only a scheduling epoch changes;
    transport epoch and in-flight identity survive rate change.
    """
    def __init__(self,hz=8000,capacity=4,diagnostic_capacity=32):
        self._check_rate(hz)
        if any(type(x)is not int or x<=0 for x in(capacity,diagnostic_capacity)):raise ValueError('positive bounded capacities required')
        self.owner=UnifiedOwner(capacity,diagnostic_capacity)
        self.rate_hz=hz;self.generation=1;self.slot=0;self.last_serial=-1
        self.delivered_count=0;self._busy=False
    @staticmethod
    def _check_rate(hz):
        if type(hz)is not int or hz not in DIVISORS:raise ValueError('shared ordinary 1000/2000/4000/8000 rates only')
    @property
    def epoch(self):return self.owner.epoch
    @property
    def kind(self):return 'qualified_direct_ready'if DIVISORS[self.rate_hz]==0 else 'qualified_software_slot'
    @property
    def current_token(self):
        s=self.owner.transport
        return None if s.inflight is None else Token(s.inflight[0],s.inflight[1].seq,s.inflight_attempt)
    def _reset_generation(self):
        self.generation+=1;self.slot=0;self.last_serial=-1
        self.owner.reset_ready_domain()
    def _atomic(self,fn,*args,**kwargs):
        # Serialize one public event at a time by contract; no nested entry.
        # Not a real RTOS synchronization primitive or thread-safe API.
        if self._busy:raise RuntimeError('serialized owner cannot be reentered')
        self._busy=True
        try:return fn(*args,**kwargs)
        finally:self._busy=False
    def change_rate(self,hz,*,epoch,generation,confirmed,t):
        self._check_rate(hz)
        return self._atomic(self._change,hz,epoch,generation,confirmed,t)
    def _change(self,hz,epoch,generation,confirmed,t):
        s=self.owner.transport;s.advance(t)
        if confirmed is not True or epoch!=self.epoch or generation!=self.generation or not s.active or self.owner.closing:return False
        if hz==self.rate_hz:return False  # idempotent selection does not rephase
        self.rate_hz=hz;self._reset_generation();return True
    def intake(self,event,t,outcome=Submit.ACCEPTED):return self._atomic(self.owner.intake,event,t,outcome)
    def service(self,event,t,outcome=Submit.ACCEPTED):return self._atomic(self._service,event,t,outcome)
    def _service(self,event,t,outcome):
        if not isinstance(event,Opportunity)or not isinstance(outcome,Submit):raise ValueError('qualified ordinary opportunity/outcome required')
        s=self.owner.transport;s.advance(t)
        if not s.active or event.epoch!=self.epoch or event.generation!=self.generation or event.kind!=self.kind or event.serial<=self.last_serial:return ServiceResult.IGNORED
        self.last_serial=event.serial;div=DIVISORS[self.rate_hz]
        # Receiver reference policy: count only supplied qualified slots,
        # consume each due opportunity even if empty/busy, never bank low-rate
        # timing credits. Direct 8K may retain ONE explicit ready credit.
        if div:
            self.slot+=1
            if self.slot<div:return ServiceResult.DIVIDED
            self.slot=0
        if not event.ready:
            self.owner.revoke_ready(self.epoch,event.serial,t)
            return ServiceResult.UNREADY
        if div and not s.queue:
            self.owner.revoke_ready(self.epoch,event.serial,t)
            return ServiceResult.EMPTY
        n=s.next_attempt;self.owner.ready(self.epoch,event.serial,t,outcome)
        if s.next_attempt!=n:return ServiceResult.ATTEMPT
        return ServiceResult.CREDIT if s.ready else ServiceResult.BUSY
    def terminal(self,token,status,t):return self._atomic(self._terminal,token,status,t)
    def _terminal(self,token,status,t):
        if not isinstance(token,Token)or status not in ('delivered','not-delivered','unknown'):raise ValueError('exact ordinary token and semantic terminal status required')
        # NEVER manufacture a readiness credit from a terminal. A separate
        # current-generation Opportunity is supplied even when same instant.
        result=self.owner.terminal(token.epoch,token.report,token.attempt,status,t)
        if result and status=='delivered':self.delivered_count+=1
        return result
    def tick(self,kind,t):return self._atomic(self.owner.tick,kind,t)
    def phase_hint(self,epoch,serial,stamp,t,qualified=True):return self._atomic(self.owner.phase_hint,epoch,serial,stamp,t,qualified)
    def begin_transition(self,t,source_quiescent):return self._atomic(self.owner.begin_transition,t,source_quiescent)
    def cancel_transition(self,t):return self._atomic(self.owner.cancel_transition,t)
    def interrupt(self,t):return self._atomic(self.owner.interrupt,t)
    def finish_transition(self,new_epoch,t,source_quiescent,authoritative_neutral):
        return self._atomic(self._finish,new_epoch,t,source_quiescent,authoritative_neutral)
    def _finish(self,new_epoch,t,source_quiescent,authoritative_neutral):
        if not self.owner.finish_transition(new_epoch,t,source_quiescent,authoritative_neutral):return False
        self._reset_generation();return True
    def snapshot(self):
        s=self.owner.transport
        v=self.owner.snapshot();v.update(rate_hz=self.rate_hz,rate_generation=self.generation,partial_slot_count=self.slot,last_service_serial=self.last_serial,
          ready_credit=s.ready,queued_payloads=[r.payload.hex()for r in s.queue],attempt_trace=[n.record()for n in s.notices],attempt_total=s.next_attempt,delivered_total=self.delivered_count,
          delivered_trace_payloads=[r.payload.hex()for r in s.completed],diagnostic_limit=s.notices.maxlen,owner_capacity=s.capacity)
        return v
