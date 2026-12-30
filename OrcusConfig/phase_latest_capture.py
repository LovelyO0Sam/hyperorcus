"""Offline latest-only capture observer, NOT a frame scheduler or GPIO driver.

One GRTC CC slot overwrites past captures. A valid timestamp can bound the
age of the latest recorded event, but it cannot count intervening events.
No inferred exposure frames, no feedback adjustment, no hardware I/O.
"""
from dataclasses import dataclass
from phase_edge_capture import TIME_MASK,distance

@dataclass(frozen=True)
class LatestEvidence:
    enabled: bool=False
    exclusive_cc_owned: bool=False
    capture_route_verified: bool=False
    pair_read_coherence_verified: bool=False
    clock_and_epoch_verified: bool=False
    actual_capture_validity_verified: bool=False
    lifecycle_verified: bool=False

    def ready(self):
        return all(x is True for x in vars(self).values())

@dataclass(frozen=True)
class Capture:
    epoch: int
    before: int
    after: int
    high0: int
    low: int
    high1: int
    valid: bool=False

@dataclass(frozen=True)
class Estimate:
    status: str
    latest: int|None=None
    age_min: int|None=None
    age_max: int|None=None
    time_since_observed_capture: int|None=None
    event_count_known: bool=False
    frame_clock_verified: bool=False

class ObserveLatest:
    """Bounded modular timestamp age, fail closed and rebaseline on loss.

    Explicit hardware coherence and capture validity contracts are required:
    high/low/high equality alone does not prove atomicity across async domains.
    Example limits are simulation parameters, not measured ORCUS constants.
    """
    def __init__(self,max_width=8,max_gap=1_000_000,max_age=1_000_000):
        if any(type(x) is not int or not 0<x<(1<<51) for x in
               (max_width,max_gap,max_age)) or max_width>min(max_gap,max_age):
            raise ValueError("unsafe bounds")
        self.max_width=max_width
        self.max_gap=max_gap
        self.max_age=max_age
        self.prior=None

    def bad(self,status):
        self.prior=None
        return Estimate(status)

    def observe(self,record,evidence=LatestEvidence()):
        if not evidence.ready():
            return self.bad("disabled_or_unverified")
        if record.valid is not True:
            return self.bad("no_valid_capture")
        for v,mask in ((record.epoch,0xffffffff),(record.before,TIME_MASK),
                       (record.after,TIME_MASK),(record.high0,0xfffff),
                       (record.high1,0xfffff),(record.low,0xffffffff)):
            if type(v) is not int or not 0<=v<=mask:
                return self.bad("invalid_fields")
        if record.high0!=record.high1:
            return self.bad("torn_capture")
        width=distance(record.after,record.before,TIME_MASK)
        if width>self.max_width:
            return self.bad("read_window_too_wide")
        t=record.low|(record.high0<<32)
        age_max=distance(record.after,t,TIME_MASK)
        if age_max>self.max_age:
            return self.bad("stale_or_future_capture")
        # If the capture update happened during the bracket, before can
        # be older than capture. Lower age bound is zero in that case.
        age_min=max(0,age_max-width)
        old=self.prior
        self.prior=(record.epoch,record.before,record.after,t)
        if old is None or old[0]!=record.epoch:
            return Estimate("baseline",t,age_min,age_max)
        span=distance(record.after,old[1],TIME_MASK)
        gap=distance(record.before,old[2],TIME_MASK)
        if not 0<span<=self.max_gap or gap>self.max_gap:
            return self.bad("observation_gap_or_backwards")
        if t==old[3]:
            # It is only unchanged CC content, not a guarantee no pulse.
            return Estimate("unchanged_capture_value",t,age_min,age_max)
        delta=distance(t,old[3],TIME_MASK)
        if delta>self.max_age+self.max_gap or distance(t,old[1],TIME_MASK)>span:
            return self.bad("capture_went_backwards_or_far_outside_bracket")
        return Estimate("new_latest_capture_value",t,age_min,age_max,delta)