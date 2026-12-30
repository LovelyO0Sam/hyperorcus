"""Source-level ordinary wheel event adapter for W160 single report owner.

Reference ONLY. No device, HID, peripheral, actual firmware or transport API.
An adapter must provide one serialized ingress order, retention on refusal,
and qualified same-epoch readiness / definitive report AND attempt identity. Existing
ORCUS firmware has not been shown to meet these prerequisites.
"""
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'W160-LAB'))
from event_reference import Reference,Report

class Submit(Enum):
    ACCEPTED='accepted-by-adapter'
    REJECTED='definitely-not-accepted'
    UNKNOWN='acceptance-ambiguous'

class Intake(Enum):
    ACCEPTED='owner-accepted-event'
    DUPLICATE='identical-last-event-already-owned'
    BACKPRESSURE='source-retains-event'
    CLOSED='source-retains-event-transition'
    STALE='old-epoch-or-unverified-old-ordinal'
    ORDER='out-of-order-source-event'
    CONFLICT='same-ordinal-different-event'

@dataclass(frozen=True)
class OrdinaryEvent:
    """Ordinal is assigned once at the common serialized ordinary ingress.
    Physical callback timestamps are not used as an ordering or identity key.
    No legacy pending-wheel copy may accompany the motion event.
    """
    epoch:int
    ordinal:int
    kind:str
    x:int=0
    y:int=0
    wheel:int=0
    buttons:int|None=None
    def __post_init__(self):
        assert self.epoch>0 and self.ordinal>=0
        if self.kind=='wheel':
            assert self.wheel in (-1,1) and self.x==self.y==0 and self.buttons is None
        elif self.kind=='motion':
            assert -32768<=self.x<=32767 and -32768<=self.y<=32767
            assert self.wheel==0 and self.buttons is None
        elif self.kind=='buttons':
            assert self.x==self.y==self.wheel==0 and self.buttons is not None and 0<=self.buttons<=31
        else:
            raise ValueError('ordinary wheel, motion, or button state only')

class QualifiedTransport(Reference):
    """Use W160 queue, immutable report, one-in-flight, terminal, lifecycle,
    phase metadata and cadence. Only widen submit outcome from bool to a
    tri-state which can explicitly retain an uncertain report identity.
    """
    def __init__(self,capacity):
        super().__init__(capacity)
        self.next_attempt=0
        self.inflight_attempt=None

    def _attempt(self,adapter_accept):
        assert isinstance(adapter_accept,Submit)
        if (not self.active or not self.ready or self.inflight is not None
                or self.terminal_unknown or not self.queue):
            return False
        report=self.queue[0]
        self.ready=False
        attempt=self.next_attempt;self.next_attempt+=1
        self.attempts.append((self.now,report.seq,attempt,adapter_accept.value,self.phase_opportunity()))
        if adapter_accept is Submit.ACCEPTED:
            self.inflight=(self.epoch,report)
            self.inflight_attempt=attempt
        elif adapter_accept is Submit.UNKNOWN:
            # Retain same head/attempt identity; not a claim it was accepted.
            self.inflight=(self.epoch,report)
            self.inflight_attempt=attempt
            self.terminal_unknown=True
        # A definitive rejection leaves the same immutable head in our FIFO.
        return adapter_accept is Submit.ACCEPTED

class OrdinaryOwner:
    """Exactly ONE ordinary report owner. Every method is an event in the
    same serialized owner's loop; never call these methods concurrently or
    synchronously reenter from the transport callback.

    Producers keep source ownership through a refusal. A successful intake
    transfers ownership even if the first transport attempt fails. The
    blocked identity below is only a bounded retry-consistency witness;
    it does NOT transfer payload ownership or create another report queue.
    """
    def __init__(self,capacity=4):
        assert capacity>0
        self.transport=QualifiedTransport(capacity)
        self.next_input=0
        self.buttons=0
        self.last_accepted=None
        self.blocked=None
        self.closing=False
        self.abrupt=False
        self.seen_ready=-1

    @property
    def epoch(self):return self.transport.epoch

    def intake(self,event,t,outcome=Submit.ACCEPTED):
        assert isinstance(event,OrdinaryEvent) and isinstance(outcome,Submit)
        s=self.transport;s.advance(t)
        if event.epoch!=self.epoch:return Intake.STALE
        if event.ordinal<self.next_input:
            # Bounded exact last-event acknowledgement only. Older unverified
            # ordinals are stale, not an invented successful acknowledgement.
            return Intake.DUPLICATE if event==self.last_accepted else Intake.STALE
        if event.ordinal>self.next_input:return Intake.ORDER
        if self.blocked is not None and event!=self.blocked:return Intake.CONFLICT
        if self.closing or not s.active:
            self.blocked=event
            return Intake.CLOSED

        # The wheel event has its own report eligibility; no sensor sample,
        # next phase, or later motion event is required at this point.
        next_buttons=self.buttons if event.kind!='buttons' else event.buttons
        needs_report=(event.kind=='wheel' or event.kind=='motion' and bool(event.x or event.y)
                      or event.kind=='buttons' and next_buttons!=self.buttons)
        if needs_report:
            r=Report(s.next_seq,next_buttons,event.x,event.y,event.wheel)
            if not s.publish(r,t,adapter_accept=outcome):
                self.blocked=event
                return Intake.BACKPRESSURE
        # A valid zero motion sample / same button mask is a consumed ordinary
        # observation but does not duplicate a previous wheel report or force
        # retry. The old firmware's shared pending wheel is NOT an input here.
        self.buttons=next_buttons
        self.last_accepted=event
        self.next_input+=1
        self.blocked=None
        return Intake.ACCEPTED

    def ready(self,epoch,serial,t,outcome=Submit.ACCEPTED):
        assert isinstance(outcome,Submit)
        s=self.transport;s.advance(t)
        if epoch!=self.epoch or serial<=self.seen_ready:return False
        # A readiness notification received before precise terminal identity,
        # while stopped or ambiguous, is not reusable as a future ready token.
        # No path fabricates readiness from a new wheel sample, timer or SOF.
        self.seen_ready=serial
        if not s.active or s.inflight is not None or s.terminal_unknown:return False
        return s.transport_ready(epoch,serial,t,adapter_accept=outcome)

    def revoke_ready(self,epoch,serial,t):
        """A qualified original transport-unavailable notification withdraws
        the unused ready credit; it does not change the in-flight owner."""
        s=self.transport;s.advance(t)
        if epoch!=self.epoch or serial<=self.seen_ready:return False
        self.seen_ready=serial;s.ready=False
        return True

    def terminal(self,epoch,report_id,attempt_id,status,t,ready_serial=None,outcome=Submit.ACCEPTED):
        assert isinstance(outcome,Submit)
        s=self.transport;s.advance(t)
        if (s.inflight is None or (epoch,report_id)!=(s.inflight[0],s.inflight[1].seq)
                or attempt_id!=s.inflight_attempt):
            return False
        # Only a definitive matching terminal may also establish fresh ready.
        credit=None
        if (status in ('delivered','not-delivered') and epoch==self.epoch
                and s.active and ready_serial is not None and ready_serial>self.seen_ready):
            self.seen_ready=ready_serial
            credit=ready_serial
        if status in ('delivered','not-delivered'):
            # Clear old attempt before Reference.terminal may dispatch the
            # next head with a newly supplied ready token. Never clear a new
            # attempt identity after a synchronous serialized transition.
            s.inflight_attempt=None
        return s.terminal(epoch,report_id,status,t,credit,adapter_accept=outcome)

    def tick(self,kind,t):
        # Original W160 independent maintenance/wheel cadence; does not send
        # or force retry (wheel scan may separately produce accepted input).
        return self.transport.tick(kind,t)

    def phase_hint(self,epoch,serial,stamp,t,qualified=True):
        return self.transport.phase_hint(epoch,serial,stamp,t,qualified)

    def begin_transition(self,t,source_quiescent):
        """Controlled stop accepting ingress, but drain already owned reports
        only on actual readiness. External source must confirm no retained or
        ordered earlier event awaiting intake. Held-button reconciliation is
        explicitly outside this minimal reference.
        """
        self.transport.advance(t)
        if (self.closing or not self.transport.active or not source_quiescent
                or self.blocked is not None or self.buttons!=0):
            return False
        self.closing=True
        return True

    def cancel_transition(self,t):
        self.transport.advance(t)
        if not self.closing or self.abrupt or not self.transport.active:return False
        # A late event was refused and stays with the source. Reopening can
        # accept that same retained event; never silently discard it.
        self.closing=False
        return True

    def interrupt(self,t):
        """Abrupt connection loss: preserve ownership, not a synthetic known
        cancellation. No auto replay or new epoch across uncertainty.
        """
        self.closing=True;self.abrupt=True
        self.transport.stop(t)

    def finish_transition(self,new_epoch,t,source_quiescent,authoritative_neutral):
        s=self.transport;s.advance(t)
        if (not self.closing or not source_quiescent or not authoritative_neutral or self.buttons!=0
                or self.blocked is not None or s.queue or s.inflight is not None
                or s.terminal_unknown or new_epoch<=self.epoch):
            return False
        if s.active:s.stop(t)
        if not s.resume(new_epoch,t):return False
        self.next_input=0;self.last_accepted=None
        self.closing=False;self.abrupt=False;self.seen_ready=-1
        return True

    def snapshot(self):
        s=self.transport
        return dict(epoch=s.epoch,active=s.active,closing=self.closing,buttons=self.buttons,
            source_next=self.next_input,source_refusal_ordinal=None if self.blocked is None else self.blocked.ordinal,
            queued_report_ids=[r.seq for r in s.queue],
            inflight=None if s.inflight is None else (s.inflight[0],s.inflight[1].seq),
            inflight_attempt=s.inflight_attempt,terminal_unknown=s.terminal_unknown,seen_ready=self.seen_ready,
            attempts=list(s.attempts),
            completed=[(r.seq,r.buttons,r.x,r.y,r.wheel)for r in s.completed])

