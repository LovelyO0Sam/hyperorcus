"""Fail-closed OFFLINE model for a hypothetical hardware edge counter/capture.

No GPIO/DPPI/tasks/register addresses, hardware calls, writes or deployment.
Pairs are only considered when an *independently proven* atomic acquisition
contract associates one hardware counter increment with one latest timestamp,
including propagation, capture ordering, overflow, ownership and epoch reset.
Timestamp equality alone is NOT such a contract.
"""
from dataclasses import dataclass

TIME_MASK = (1 << 52) - 1
COUNT_MASK = (1 << 32) - 1


def distance(new, old, mask):
    return (new-old) & mask


@dataclass(frozen=True)
class Evidence:
    enabled: bool = False
    gpio_input_pullup_unchanged: bool = False
    periphery_ownership_verified: bool = False
    exclusive_native_allocations: bool = False
    route_and_permission_verified: bool = False
    coherent_count_capture_verified: bool = False
    bounded_event_rate_verified: bool = False
    lifecycle_and_shutdown_verified: bool = False

    def ready(self):
        return all(v is True for v in vars(self).values())


@dataclass(frozen=True)
class Snapshot:
    epoch: int
    start: int
    end: int
    count0: int
    count1: int
    last0: int | None
    last1: int | None
    hardware_valid: bool = False


@dataclass(frozen=True)
class Result:
    status: str
    count: int = 0
    last_edge: int | None = None
    irretrievable_timestamps: int = 0
    frame_clock_verified: bool = False


class EdgeObserver:
    """Offline estimator: bounded modular math, baseline invalidation on any failure.

    max_gap_ticks, max_snapshot_ticks and max_edges_per_tick are exemplary
    simulation limits; actual values require independently established time
    units and guaranteed bounds. Integer rate ceiling may be conservative.
    """
    def __init__(self, max_gap_ticks=1_000_000, max_snapshot_ticks=8,
                 max_edges_per_tick=1):
        vals = (max_gap_ticks, max_snapshot_ticks, max_edges_per_tick)
        if any(type(v) is not int or v <= 0 for v in vals):
            raise ValueError("positive integer bounds required")
        if not max_snapshot_ticks <= max_gap_ticks < (1 << 51):
            raise ValueError("invalid time bounds")
        if max_gap_ticks * max_edges_per_tick >= (1 << 32):
            raise ValueError("ambiguous counter wrap")
        self.max_gap = max_gap_ticks
        self.max_width = max_snapshot_ticks
        self.max_rate = max_edges_per_tick
        self.prior = None

    def _invalid(self, reason):
        self.prior = None
        return Result(reason)

    def observe(self, sample, evidence=Evidence()):
        if not evidence.ready():
            return self._invalid("disabled_or_unverified")
        if sample.hardware_valid is not True:
            return self._invalid("invalid_hardware")
        if type(sample.epoch) is not int or not 0 <= sample.epoch <= COUNT_MASK:
            return self._invalid("invalid_epoch")
        for v, mask in [(sample.start,TIME_MASK),(sample.end,TIME_MASK),
                        (sample.count0,COUNT_MASK),(sample.count1,COUNT_MASK)]:
            if type(v) is not int or not 0 <= v <= mask:
                return self._invalid("invalid_fields")
        for v in (sample.last0,sample.last1):
            if v is not None and (type(v) is not int or not 0 <= v <= TIME_MASK):
                return self._invalid("invalid_fields")
        width = distance(sample.end,sample.start,TIME_MASK)
        if width > self.max_width:
            return self._invalid("snapshot_too_wide")
        if sample.count0 != sample.count1 or sample.last0 != sample.last1:
            return self._invalid("torn_snapshot")
        old = self.prior
        if old is None or old.epoch != sample.epoch:
            self.prior = sample
            return Result("baseline")
        span = distance(sample.end,old.start,TIME_MASK)
        since_end = distance(sample.start,old.end,TIME_MASK)
        if not 0 < span <= self.max_gap or since_end > self.max_gap:
            return self._invalid("gap_or_clock_backwards")
        count = distance(sample.count1,old.count1,COUNT_MASK)
        if count > span*self.max_rate:
            return self._invalid("count_outside_bound")
        edge = sample.last1
        if count == 0:
            if edge != old.last1:
                return self._invalid("timestamp_without_count")
        else:
            if edge is None or distance(edge,old.start,TIME_MASK) > span:
                return self._invalid("edge_outside_bracket")
        self.prior = sample
        # Even a valid hardware count of N edges preserves at most one of
        # their timestamps. It does not establish physical/exposure frames.
        return Result("observed_edges",count,edge if count else None,max(0,count-1))