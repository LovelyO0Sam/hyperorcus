"""Disabled-by-default model of a possible ORCUS 8K RF-to-USB phase servo.

Only a positive unsigned stretch is supported by the verified stock 0xAA
mouse branch. This model proposes bounded amounts; it NEVER sends packets,
writes registers or claims that receiver pending/ack lifecycle is implemented.
"""
from collections import deque, Counter
from dataclasses import dataclass
import math
import statistics

PERIOD=125.0


def wrap(error, period=PERIOD):
    return (error+period/2)%period-period/2


def planning_bound(processing_us,poll_offsets_us,*,margin_us=8.0,min_count=1000):
    """Conservative arrival phase bound before the next actual USB poll.

    Measured, associated stage samples only. This is a planning calculation,
    not a verified ORCUS setpoint; tails remain uncertain for finite data.
    poll_offsets_us are signed relative to *next* SOF, not USB intervals.
    """
    proc=sorted(processing_us);poll=sorted(poll_offsets_us)
    if len(proc)<min_count or len(poll)<min_count:
        return None
    if not (math.isfinite(margin_us) and margin_us>0):
        raise ValueError('Invalid margin')
    if any(not math.isfinite(x) or x<0 for x in proc):
        raise ValueError('Invalid processing duration')
    if any(not math.isfinite(x) or abs(x)>=PERIOD for x in poll):
        raise ValueError('Invalid poll phase offset')
    p999=proc[math.ceil(.999*len(proc))-1]
    poll_low=poll[max(0,math.ceil(.001*len(poll))-1)]
    bound=PERIOD+poll_low-p999-margin_us
    if not 0<bound<PERIOD:
        return None
    return dict(latest_arrival_bound_us=bound,processing_p999_us=p999,
                poll_p001_us=poll_low,margin_us=margin_us)


@dataclass(frozen=True)
class Proposal:
    epoch: str
    id: int
    issued_slot: int
    stretch_us: int


class RFServo:
    # Conservative *synthetic prototype limits*, not verified air settings.
    MAX_STRETCH=4
    MIN_SPACING=32
    ACK_TIMEOUT=12
    MAX_GAP=8
    CAPTURE_WINDOW=18.0
    LATE_LIMIT=6.0
    DEAD_BAND=1.5
    MAX_DRIFT=.15
    JUMP_GATE=3.0
    NOISE_GATE=2.0
    MIN_OBS=16
    HISTORY=48

    def __init__(self,target_us):
        if (not math.isfinite(target_us)
                or not self.CAPTURE_WINDOW<=target_us<=PERIOD-self.CAPTURE_WINDOW):
            raise ValueError('Choose an interior phase from independent stage evidence')
        self.target=target_us
        self.enabled=False
        self.epoch=None
        self.pending=None
        self.state='disabled'
        self.history=deque(maxlen=self.HISTORY)
        self.stats=Counter()
        self.next_id=1
        self.last_slot=None
        self.last_good=None
        self.last_issue=None
        self.min_slot=None
        self.drift_us_per_slot=None

    def arm(self,epoch,*,transport='wireless',rate=8000,verified_reference=False):
        if self.pending is not None:
            raise ValueError('Cannot re-arm while a correction outcome is unknown')
        if getattr(self,'uncertain_epoch',None)==epoch:
            raise ValueError('Uncertain prior actuation: prove a new sync epoch first')
        if not epoch or transport!='wireless' or rate!=8000 or not verified_reference:
            raise ValueError('Need 8k wireless and explicitly verified reference/identity mapping')
        self.enabled=True
        self.epoch=epoch
        self.pending=None
        self.history.clear()
        self.state='acquiring'
        self.last_slot=None
        self.last_good=None
        self.last_issue=None
        self.min_slot=None
        self.drift_us_per_slot=None

    def fallback(self,reason):
        if self.pending is not None:
            self.uncertain_epoch=self.epoch
        self.history.clear()
        self.enabled=False
        self.pending=None
        self.state=reason
        self.stats['fallback']+=1

    def _reset_history(self):
        self.history.clear()
        self.last_good=None
        self.drift_us_per_slot=None

    def acknowledge(self,epoch,identifier,slot,*,applied):
        """Require an independently verified application indication.

        Stock 1-bit sequence alone cannot establish that a proposal's unique
        logical ID was applied; an actual producer/observer is still missing.
        No retry after an unknown result, since it could double the stretch.
        """
        p=self.pending
        if not self.enabled or p is None or epoch!=p.epoch or identifier!=p.id:
            self.stats['stale_ack']+=1
            return False
        if (not isinstance(slot,int) or slot<=p.issued_slot
                or slot>p.issued_slot+self.ACK_TIMEOUT
                or not applied):
            self.fallback('ack_uncertain')
            return False
        self.pending=None
        self._reset_history()
        self.min_slot=slot
        self.state='acquiring'
        self.stats['applied']+=1
        return True

    def observe(self,epoch,slot,phase_us):
        """Observe one scheduled RF slot; use None for invalid/missing phase.

        phase_us must be associated with the correct USB microframe on the
        same receiver timebase. Caller is responsible for validation, never
        deriving it by subtracting raw counters on different devices.
        """
        if not self.enabled:return None
        if epoch!=self.epoch or not isinstance(slot,int) or (self.last_slot is not None and slot<=self.last_slot):
            self.stats['stale_observation']+=1
            return None
        self.last_slot=slot
        if self.pending is not None:
            if slot-self.pending.issued_slot>self.ACK_TIMEOUT:
                self.fallback('ack_timeout')
            return None
        if self.min_slot is not None and slot<self.min_slot:return None
        if phase_us is None or not math.isfinite(phase_us) or not 0<=phase_us<PERIOD:
            self.stats['invalid']+=1
            if self.last_good is None or slot-self.last_good>=self.MAX_GAP:
                self._reset_history()
                self.state='holdover'
            return None
        e=wrap(phase_us-self.target)
        if abs(e)>self.CAPTURE_WINDOW:
            self.stats['out_of_window']+=1
            self._reset_history()
            self.state='outside_window'
            return None
        if self.last_good is not None:
            gap=slot-self.last_good
            if gap>self.MAX_GAP:
                self._reset_history()
                self.state='acquiring'
            elif abs(e-self.history[-1][1])>self.JUMP_GATE+self.MAX_DRIFT*gap:
                # no correction while a jump, wrap, or bad reference is unresolved
                self.stats['phase_jumps']+=1
                self._reset_history()
                self.state='acquiring'
        self.history.append((slot,e))
        self.last_good=slot
        if len(self.history)<self.MIN_OBS:
            self.state='acquiring'
            return None
        h=list(self.history)
        # Use a robust slope over separated samples, rather than a two-edge
        # derivative sensitive to IRQ jitter. All data lies in a narrow gate.
        slopes=[(v-u)/(b-a) for i,(a,u) in enumerate(h)
                for b,v in h[i+1:] if b-a>=8]
        if not slopes:return None
        drift=statistics.median(slopes)
        if abs(drift)>self.MAX_DRIFT:
            self.state='unstable'
            self.stats['unstable']+=1
            return None
        projected=[x+drift*(slot-t) for t,x in h]
        estimate=statistics.median(projected)
        if max(abs(x-estimate) for x in projected)>self.NOISE_GATE:
            self.state='unstable'
            self.stats['unstable']+=1
            return None
        self.drift_us_per_slot=drift
        if estimate>self.LATE_LIMIT:
            # A positive-only actuator must not wrap a late phase into an
            # alleged safe early position by issuing a large delay.
            self.state='late_uncontrollable'
            return None
        self.state='tracking'
        if estimate>=-self.DEAD_BAND:
            return None
        if self.last_issue is not None and slot-self.last_issue<self.MIN_SPACING:
            return None
        amount=min(self.MAX_STRETCH,max(1,math.floor(-estimate-self.DEAD_BAND/2)))
        p=Proposal(self.epoch,self.next_id,slot,amount)
        self.next_id+=1
        self.pending=p
        self.last_issue=slot
        self.state='awaiting_confirmation'
        self.stats['proposed']+=1
        return p
