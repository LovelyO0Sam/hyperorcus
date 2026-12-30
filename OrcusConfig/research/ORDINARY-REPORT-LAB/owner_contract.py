"""Owner-token reference for ordinary reports. Not a firmware implementation."""
from dataclasses import dataclass
from collections import deque

@dataclass(frozen=True)
class Report:
    epoch: int
    seq: int
    payload: bytes
    def __post_init__(self):
        if type(self.payload) is not bytes or len(self.payload)!=8:
            raise ValueError("8-byte immutable ordinary HID report required")

class OrderedOwner:
    """One explicit deferred source owner, ring holds immutable report copies.

    Real deployment requires a proved bounded source-retention API and a
    nonblocking ordinary service/wake that survives failure and completes.
    Those resources are not established by this model.
    """
    def __init__(self, capacity=25):
        assert capacity>0
        self.capacity=capacity
        self.epoch=1
        self.attempt=0
        self.last_id=-1
        self.ring=deque()
        self.deferred=None
        self.inflight=None
        self.quarantined=False
        self.source_released=[]
        self.completed=[]
    def _copy_into_ring(self, p):
        assert len(self.ring)<self.capacity
        self.ring.append(Report(p.epoch,p.seq,p.payload))
        self.source_released.append((p.epoch,p.seq))
    def offer(self,p):
        if p.epoch!=self.epoch:
            return "STALE_SOURCE"
        if p.seq<=self.last_id:
            return "NON_MONOTONIC"
        if self.quarantined or self.deferred is not None:
            # Caller still owns p and must not discard it; finite overload
            # remains explicit. There is no lossless/infinite queue promise.
            return "BACKPRESSURE"
        self.last_id=p.seq
        if len(self.ring)==self.capacity:
            self.deferred=p
            return "DEFERRED_RETAINED"
        self._copy_into_ring(p)
        return "ADMITTED"
    def service(self,epoch):
        # Called at an independently established ordinary readiness/wake.
        # No autonomous loop, no busy-spin, no MMIO or device operation.
        if epoch!=self.epoch or self.inflight or not self.ring or self.quarantined:
            return None
        p=self.ring[0]
        self.attempt+=1
        token=(p.epoch,p.seq,self.attempt)
        self.inflight=(token,False)
        return token,p.payload
    def submit_result(self,token,accepted):
        if self.inflight!=(token,False):
            return "STALE_OR_INVALID"
        if not accepted:
            self.inflight=None  # preserve head for later explicit service
            return "RETRY_ON_VALID_WAKE"
        self.inflight=(token,True)
        return "IN_FLIGHT"
    def complete(self,token,outcome):
        if self.inflight!=(token,True):
            return "STALE_OR_INVALID"
        if outcome=="unknown":
            # Ambiguous delivery cannot safely be auto-retried or retired.
            self.quarantined=True
            return "NEEDS_LIFECYCLE_RESOLUTION"
        if self.quarantined:
            # A second callback after ambiguity does not retroactively prove
            # ownership. Only an explicit lifecycle reset releases ambiguity.
            return "NEEDS_LIFECYCLE_RESOLUTION"
        if outcome=="not_delivered":
            # This result requires a separately proved non-delivery contract.
            self.inflight=None
            return "RETRY_ON_VALID_WAKE"
        if outcome!="delivered":
            raise ValueError("unknown completion outcome label")
        p=self.ring.popleft()
        assert (p.epoch,p.seq)==token[:2]
        self.completed.append((p.epoch,p.seq,p.payload))
        self.inflight=None
        if self.deferred is not None:
            next_owner,self.deferred=self.deferred,None
            self._copy_into_ring(next_owner)
        return "RETIRED_ONCE"
    def reset_transport_epoch(self):
        # Explicit normal lifecycle boundary, not a synthesized button or
        # motion report. Surface everything abandoned/unresolved.
        pending=[(p.epoch,p.seq) for p in self.ring]
        retained_source=(self.deferred.epoch,self.deferred.seq) if self.deferred else None
        outstanding=self.inflight[0] if self.inflight else None
        unresolved=bool(self.quarantined or outstanding)
        self.epoch+=1
        self.last_id=-1
        self.ring.clear()
        self.deferred=None
        self.inflight=None
        self.quarantined=False
        return dict(abandoned_ring_reports=pending,retained_source_abandoned=retained_source,
                    outstanding_transfer=outstanding,delivery_unresolved=unresolved)
