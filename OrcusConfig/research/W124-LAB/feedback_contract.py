"""W124 purely injected exposure-feedback/transaction safety contract.

No device access, no MMIO, no firmware, no controller law, no phase command.
This model intentionally cannot ingest actual W121 reports as live authorization.
Every source is an explicit offline synthetic input, not a verified ORCUS fact.
"""
from dataclasses import dataclass
from typing import Optional

MAX_ID=(1<<63)-1
SOURCE="injected_independent_exposure"
USB_SOURCE="injected_actual_usb_sof"
K=8

def integer(v,lo=0,hi=MAX_ID):
    return type(v) is int and lo<=v<=hi

@dataclass(frozen=True)
class Scope:
    epoch:int
    device:str
    firmware:str
    operating_mode:str
    clock:str
    calibration:str
    mapping:str

@dataclass(frozen=True)
class Qualification:
    scope:Scope
    source:str=SOURCE
    usb_source:str=USB_SOURCE
    synthetic_only:bool=True
    independent_mapping:bool=False
    one_pulse_per_exposure:bool=False
    same_calibrated_clock:bool=False
    count_coverage_proved:bool=False
    independent_frame_id:bool=False
    actual_sof_id:bool=False
    independent_target:bool=False
    prior_long_capture_admissible:bool=False
    valid_until:int=0
    period_ns:int=125_000
    period_tolerance_ns:int=2_500
    uncertainty_ns:int=300
    target_ns:int=35_000
    phase_limit_ns:int=2_000
    delivery_deadline_ns:int=5_000
    # Merely an injected capability for exercising transaction lifetimes.
    # It is not a discovered actuator, nor a permit to operate one.
    hypothetical_transaction_contract:bool=False

    def eligible(self,now):
        s=self.scope
        ids=(s.device,s.firmware,s.operating_mode,s.clock,s.calibration,s.mapping)
        return (self.synthetic_only is True and self.source==SOURCE and self.usb_source==USB_SOURCE and
                all(v is True for v in (self.independent_mapping,self.one_pulse_per_exposure,
                   self.same_calibrated_clock,self.count_coverage_proved,self.independent_frame_id,
                   self.actual_sof_id,self.independent_target,self.prior_long_capture_admissible)) and
                integer(s.epoch,1) and all(isinstance(x,str) and bool(x.strip()) for x in ids) and
                integer(self.valid_until) and self.valid_until>now and
                integer(self.period_ns,50_000,2_000_000) and
                integer(self.period_tolerance_ns,1,min(2_500,self.period_ns//20)) and
                integer(self.uncertainty_ns,1,500) and
                integer(self.target_ns,1,self.period_ns-1) and
                integer(self.phase_limit_ns,self.uncertainty_ns+1,self.period_ns//8) and
                self.uncertainty_ns<self.target_ns<self.period_ns-self.uncertainty_ns and
                integer(self.delivery_deadline_ns,1,self.period_ns//4))

@dataclass(frozen=True)
class Observation:
    scope:Scope
    slot:int
    sof_start:int
    sof_end:int
    frame_id:Optional[int]
    edge:Optional[int]
    count:int
    extra_uncertainty_ns:int=0
    source:str=SOURCE
    usb_source:str=USB_SOURCE
    coverage_complete:bool=True
    independent_count:bool=True
    independent_frame_id:bool=True
    actual_sof_id:bool=True
    coherent:bool=True
    # No motion signal is needed for a proven optical exposure. Stationary
    # with absent pulses cannot vote, but that alone never proves sensor stall.
    motion_state:str="moving"

@dataclass(frozen=True)
class Token:
    id:int
    scope:Scope
    observed_slot:int
    issued_ns:int
    deadline_ns:int

@dataclass(frozen=True)
class CleanProof:
    token:Token
    observed_at:int
    source:str="injected_independent_clean_proof"
    independent:bool=False
    unchanged_or_restored_original:bool=False
    outstanding_effect_absent:bool=False

class Gate:
    def __init__(self):
        self.q=None
        self.now=0
        self.latest_epoch=0
        self.eligible_since=0
        self.last=None
        self.last_seen_slot=None
        self.last_seen_sof_end=None
        self.last_consumed_frame=None
        self.streak=0
        self.valid_streak=0
        self.feedback_deadline=None
        self.token=None
        self.transaction_state=None
        self.debt=False
        self.committed_ns=None
        self.quarantine_ns=None
        self.next_token=1
        self.state="unarmed"
        self.reason="no qualification"
        self.last_phase_error_ns=None
        self.last_uncertainty_ns=None
        self.counters={}

    def _inc(self,k):
        self.counters[k]=self.counters.get(k,0)+1

    def _forget(self,reason,state="hold"):
        self.streak=self.valid_streak=0
        self.last=None
        self.feedback_deadline=None
        self.last_phase_error_ns=None
        self.last_uncertainty_ns=None
        self.state=state
        self.reason=reason

    def _quarantine(self,reason):
        # A committed transaction may have an effect even if the callback
        # failed, expired or was lost. Never infer original state from silence.
        self.q=None
        self.transaction_state="uncertain"
        self.quarantine_ns=self.now
        self.debt=True
        self._forget(reason,"quarantine")
        self._inc("quarantine")

    def _discard_reservation(self,reason):
        """Reservation is purely mathematical; no commit/effect occurred."""
        assert self.transaction_state=="reserved" and not self.debt
        self.token=None
        self.transaction_state=None
        self._forget(reason,"hold" if self.q else "unarmed")
        self._inc("cancelled_reservation")

    def _drop_scope(self,reason):
        self.q=None
        if self.debt or self.transaction_state in ("inflight","uncertain"):
            self._quarantine(reason)
        elif self.transaction_state=="reserved":
            self._discard_reservation(reason)
        else:self._forget(reason,"unarmed")

    def advance(self,now):
        """Call on an independently supplied monotonically advancing model clock.
        A missing observation cannot keep a previous qualification alive.
        """
        if not integer(now) or now<self.now:
            self._drop_scope("clock rollback/invalid absolute time")
            return False
        self.now=now
        if self.state=="quarantine":return False
        if self.q and now>=self.q.valid_until:
            self._drop_scope("calibration/qualification expired")
            return False
        if self.token and now>=self.token.deadline_ns:
            if self.transaction_state=="reserved":self._discard_reservation("unused reservation expired")
            elif self.transaction_state=="inflight":self._quarantine("unconfirmed transaction deadline")
        if self.feedback_deadline is not None and now>=self.feedback_deadline:
            if self.transaction_state=="reserved":self._discard_reservation("feedback expired before commit")
            elif self.transaction_state=="inflight":self._quarantine("feedback lost during transaction")
            else:self._forget("missing observation deadline")
            self._inc("missing_callback_expiry")
        return self.state!="quarantine"

    def arm(self,q,now):
        if not self.advance(now) or self.debt or self.token or self.q or self.state!="unarmed":
            return False
        if not isinstance(q,Qualification) or not isinstance(q.scope,Scope) or not q.eligible(now) or q.scope.epoch<=self.latest_epoch:
            self.reason="qualification not established or epoch reused"
            self._inc("qualification_reject")
            return False
        self.q=q
        self.latest_epoch=q.scope.epoch
        self.eligible_since=now
        self.last_seen_slot=self.last_consumed_frame=self.last_seen_sof_end=None
        self._forget("awaiting consecutive independent frames","acquiring")
        return True

    def transition(self,now,reason="operating mode/clock/mapping changed"):
        self.advance(now)
        self._drop_scope(reason)

    def _reject(self,reason,scope_invalid=False):
        self._inc(reason)
        if scope_invalid:self._drop_scope(reason)
        elif self.transaction_state=="reserved":self._discard_reservation(reason)
        elif self.transaction_state=="inflight":self._quarantine(reason)
        elif self.state!="quarantine":self._forget(reason,"hold" if self.q else "unarmed")
        return False

    def observe(self,o,now):
        if not self.advance(now) or not self.q:
            return False
        if self.transaction_state in ("reserved","inflight"):
            # New observations cannot repair or update an outstanding token.
            # Conservatively revoke; an uncommitted token has no effect.
            return self._reject("observation arrived during outstanding transaction")
        q=self.q
        if not isinstance(o,Observation):return self._reject("invalid observation")
        if o.scope!=q.scope:return self._reject("scope mismatch",True)
        if not integer(o.slot):return self._reject("invalid slot")
        if self.last_seen_slot is not None and o.slot<=self.last_seen_slot:
            return self._reject("duplicate/reordered slot")
        self.last_seen_slot=o.slot
        if (o.source!=SOURCE or o.usb_source!=USB_SOURCE or
            not all(v is True for v in (o.coverage_complete,o.independent_count,
                    o.independent_frame_id,o.actual_sof_id,o.coherent))):
            return self._reject("missing independent/coherent observation")
        if type(o.count) is not int or o.count!=1:
            return self._reject("not one exposure marker in complete microframe")
        if not integer(o.frame_id) or not integer(o.edge) or not integer(o.sof_start) or not integer(o.sof_end):
            return self._reject("missing/unwrapped timestamp or frame id")
        if self.last_consumed_frame is not None and o.frame_id<=self.last_consumed_frame:
            return self._reject("duplicate/backward exposure id")
        self.last_consumed_frame=o.frame_id
        if o.sof_start<self.eligible_since:return self._reject("observation interval predates qualification or clean proof")
        span=o.sof_end-o.sof_start
        if span<=0 or abs(span-q.period_ns)>q.period_tolerance_ns:
            return self._reject("actual SOF interval out of bounds")
        if self.last_seen_sof_end is not None and o.sof_end<=self.last_seen_sof_end:
            return self._reject("duplicate/backward absolute SOF epoch")
        self.last_seen_sof_end=o.sof_end
        if not 0<=now-o.sof_end<q.delivery_deadline_ns:
            return self._reject("late or future observation")
        if not integer(o.extra_uncertainty_ns,0,500):
            return self._reject("uncertainty missing")
        u=q.uncertainty_ns+o.extra_uncertainty_ns
        if u>500:return self._reject("combined uncertainty too large")
        # No boundary guessing. Corrected absolute edge is supplied, not
        # derived from receipt time or a modulo-only phase tag.
        if not o.sof_start+u<o.edge<o.sof_end-u:
            return self._reject("ambiguous/outside exposure interval")
        if self.last:
            if (o.slot!=self.last.slot+1 or o.frame_id!=self.last.frame_id+1 or
                o.sof_start!=self.last.sof_end or o.edge<=self.last.edge):
                return self._reject("gap/alias/cycle slip across complete intervals")
        # Actual SOF-relative target; rescale using integer arithmetic.
        target=(q.target_ns*span+q.period_ns//2)//q.period_ns
        d=(o.edge-o.sof_start-target+span//2)%span-span//2
        self.last=o
        self.feedback_deadline=min(q.valid_until,o.sof_end+q.period_ns+q.period_tolerance_ns+q.delivery_deadline_ns)
        self.last_phase_error_ns=d
        self.last_uncertainty_ns=u
        self.valid_streak=min(K,self.valid_streak+1)
        self.streak=min(K,self.streak+1) if abs(d)+u<=q.phase_limit_ns else 0
        self.state="feedback_qualified_in_model" if self.streak==K else "acquiring"
        self.reason="conditional synthetic feedback only" if self.streak==K else "reacquiring independent contiguous evidence"
        self._inc("accepted_frame")
        return True

    def reserve(self,now):
        """Test-only one-shot transaction token. No value, sign, command,
        firmware interface or actuator choice is represented. This merely
        verifies invalidation/retirement under hypothetical injected capability.
        """
        if not self.advance(now) or not self.q or self.token or self.debt:
            return None
        if self.state!="feedback_qualified_in_model" or self.q.hypothetical_transaction_contract is not True or not self.last:
            return None
        deadline=min(self.q.valid_until,self.last.sof_end+self.q.delivery_deadline_ns)
        if now>=deadline:return None
        t=Token(self.next_token,self.q.scope,self.last.slot,now,deadline)
        self.next_token+=1
        self.token=t
        self.transaction_state="reserved"
        self.state="reserved"
        self._inc("synthetic_reservations")
        return t

    def commit(self,t,now):
        if not self.advance(now) or self.transaction_state!="reserved" or t!=self.token or not self.q:
            return False
        if t.scope!=self.q.scope or not self.last or t.observed_slot!=self.last.slot or now<t.issued_ns or now>=t.deadline_ns:
            self._discard_reservation("reservation lost scope/freshness")
            return False
        self.transaction_state="inflight"
        self.committed_ns=now
        self.debt=True  # unknown until independently established clean
        self._forget("hypothetical committed effect, outcome not assumed","inflight")
        self._inc("synthetic_commits")
        return True

    def cancel(self,t,now):
        if not self.advance(now) or self.transaction_state!="reserved" or t!=self.token:
            return False
        self._discard_reservation("cancelled before any simulated effect")
        return True

    def ack(self,t,now,clean=None):
        """An ACK is not proof of no persistent effect. CleanProof is separate.
        Matching confirmed outcome still resets the evidence streak.
        """
        if not self.advance(now):return False
        if self.transaction_state!="inflight" or t!=self.token:
            self._inc("unmatched_ack")
            return False
        if not self._valid_clean(clean,t,now,self.committed_ns) or now>=t.deadline_ns:
            self._quarantine("unconfirmed clean completion")
            return False
        self.token=None
        self.transaction_state=None
        self.debt=False
        self.committed_ns=None
        self.eligible_since=now
        self._forget("independent clean proof; full new feedback streak required","acquiring")
        self._inc("clean_simulated_completion")
        return True

    @staticmethod
    def _valid_clean(p,t,now,committed_ns):
        return (isinstance(p,CleanProof) and p.token==t and p.source=="injected_independent_clean_proof" and
                p.independent is True and p.unchanged_or_restored_original is True and
                p.outstanding_effect_absent is True and integer(p.observed_at) and
                integer(committed_ns) and committed_ns<p.observed_at<=now)

    def recovery(self,p,now):
        """Only injected independent proof of original clean state can retire
        uncertain debt. It is not an attempted restore or a recommendation.
        New epoch/new qualification is mandatory afterwards.
        """
        if not integer(now) or now<self.now:
            self.advance(now)
            return False
        self.advance(now)
        if self.state!="quarantine" or not self.debt or not self.token or not self._valid_clean(p,self.token,now,self.committed_ns) or p.observed_at<=self.quarantine_ns:
            return False
        self.token=None
        self.transaction_state=None
        self.debt=False
        self.committed_ns=None
        self.quarantine_ns=None
        self.q=None
        self._forget("independent clean proof; new qualification epoch required","unarmed")
        self._inc("retired_simulated_debt")
        return True

    def report(self,now):
        clock_ok=self.advance(now)
        return dict(model_only=True,synthetic_injected_observations=True,
                    sensorlock_verified=False,frame_sync_verified=False,
                    orcus_hardware_verified=False,physical_latency_measured=False,
                    actuator_supported=False,physical_commands_emitted=0,
                    current_synthetic_feedback_qualified=(clock_ok and self.state=="feedback_qualified_in_model" and
                        self.q is not None and self.token is None and not self.debt),
                    state=self.state,reason=self.reason,consecutive_qualified=self.streak,
                    consecutive_fresh=self.valid_streak,phase_error_ns=self.last_phase_error_ns,
                    uncertainty_ns=self.last_uncertainty_ns,unknown_hypothetical_effect=self.debt,
                    scope_epoch=self.q.scope.epoch if self.q else None,counters=dict(self.counters))




