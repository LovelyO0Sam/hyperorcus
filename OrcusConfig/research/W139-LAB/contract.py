"""W139 abstract input publication contract; no firmware, device, or memory allocation.
Happy-path semantics only at the existing application acceptance boundary,
not eventual physical host USB/RF delivery. All storage/identity assumptions
are intentionally abstract and NOT asserted to exist on ORCUS.
"""
from dataclasses import dataclass
from itertools import product
from pathlib import Path
import json

def clamp(x):return max(-32768,min(32767,x))
def signed8(x):return (x+128)%256-128
@dataclass(frozen=True)
class Event:
    serial:int
    kind:str
    data:tuple
@dataclass(frozen=True)
class Lease:
    epoch:int
    serial:int
    owner:str
    prefix:tuple
    payload:tuple
def fold(events):
    x=y=wheel=0;wheel_event=False
    for e in events:
        if e.kind=='motion':
            x=clamp(x+e.data[0]);y=clamp(y+e.data[1])
        elif e.kind=='wheel':
            wheel=signed8(wheel+e.data[0]);wheel_event=True
        else:raise ValueError(e.kind)
    return (x,y,wheel,wheel_event)
class Queue:
    """Proof contract; not a proposed in-device allocation.
    Overflow is explicitly reported; this differs from stock's ninth purge.
    """
    def __init__(self,capacity=8):
        self.capacity=capacity;self.epoch=1;self.serial=0;self.pending=[]
        self.active=None;self.unknown=False;self.accepted=[];self.dropped=[]
        self.button_events=[];self.button_state=0
    def seq(self):
        self.serial+=1;return self.serial
    def push(self,kind,*data):
        e=Event(self.seq(),kind,tuple(data))
        if len(self.pending)>=self.capacity:
            self.dropped.append(('capacity-rejected',e));return None
        self.pending.append(e);return e
    def begin(self,owner):
        if owner not in ('timer','worker'):raise ValueError(owner)
        if self.active is not None or self.unknown or not self.pending:return None
        prefix=tuple(self.pending)
        self.active=Lease(self.epoch,self.seq(),owner,prefix,fold(prefix))
        return self.active
    def finish(self,lease,outcome,proof=True):
        if lease is None or lease!=self.active or lease.epoch!=self.epoch:return False
        if not proof or outcome=='unknown':
            self.unknown=True;return False
        if outcome=='accepted':
            n=len(lease.prefix)
            if tuple(self.pending[:n])!=lease.prefix:raise AssertionError('prefix ownership')
            self.accepted.extend(lease.prefix);del self.pending[:n]
        elif outcome!='rejected':raise ValueError(outcome)
        self.active=None;self.unknown=False;return True
    def reset(self):
        if self.active is not None or self.unknown:return False
        self.dropped.extend(('explicit-mode-discard',e)for e in self.pending)
        self.pending.clear();self.epoch+=1;return True
    def button(self,k,pressed,accepted=True):
        # Abstract separate native direct / queued path. Not an assurance
        # that actual USB completion identity or on-air ordering exists.
        x=1<<(k-1)
        self.button_state=(self.button_state|x)if pressed else(self.button_state&~x)
        self.button_events.append((self.seq(),k,pressed,accepted))
        return accepted
def main():
    count=0
    for mode,owner,prior,new,accept,wheel in product((0,1),('timer','worker'),((-32768,32767),(32760,-32761),(0,0)),((20,-20),(-20,20),(0,0)),(False,True),(-1,1)):
        q=Queue();a=q.push('motion',*prior);b=q.push('wheel',wheel)
        z=q.begin(owner);assert z and z.prefix==(a,b)
        assert q.begin('worker'if owner=='timer'else'timer') is None
        c=q.push('motion',*new);d=q.push('wheel',-wheel)
        assert q.button(1,True) and q.button(1,False) and q.button_state==0
        assert q.finish(z,'accepted'if accept else'rejected')
        assert q.pending==([c,d]if accept else[a,b,c,d])
        retry=q.begin('timer');assert retry.payload==fold(tuple(q.pending))
        assert not q.finish(z,'accepted')
        assert q.finish(retry,'accepted') and not q.pending
        assert q.accepted==[a,b,c,d]
        assert [r[2]for r in q.button_events]==[True,False]
        count+=1
    rollover=0
    for outcome in ('accepted','rejected'):
        q=Queue()
        for i in range(257):
            a=q.push('motion',1,-1);snap=q.begin('timer')
            assert q.finish(snap,'unknown') is False and not q.reset() and q.begin('worker') is None
            assert q.finish(snap,outcome,proof=False) is False
            assert q.finish(snap,outcome,proof=True)
            if outcome=='accepted':assert q.accepted[-1]==a
            else:assert q.pending==[a]
            assert q.reset()
            q.push('motion',1,-1);next_snap=q.begin('worker')
            assert snap.payload==next_snap.payload and snap.epoch!=next_snap.epoch
            assert not q.finish(snap,'accepted')
            assert q.finish(next_snap,'accepted') and not q.pending
            rollover+=1
    pressure=0
    for owner,accept,late in product(('timer','worker'),('accepted','rejected'),range(1,10)):
        q=Queue(capacity=8);old=q.push('motion',1,1);z=q.begin(owner)
        for i in range(late):q.push('wheel',1)
        assert len(q.pending)<=8 and q.pending[0]==old
        assert len(q.dropped)==max(0,late-7)
        assert q.finish(z,accept)
        r=q.begin('timer');assert r and q.finish(r,'accepted')
        assert not q.pending and len(q.accepted)+len(q.dropped)==late+1
        assert len(set(e.serial for e in q.accepted))==len(q.accepted)
        pressure+=1
    # Nonassociative signed saturation rules out subtract-snapshot and
    # detach/merge rollback as exact substitutes for ordinary ordered input.
    pending=32760;new=20
    subtract=clamp(pending+new)-pending
    assert subtract==7 and subtract!=new
    old=32767;deltas=(100,-100)
    sequential=clamp(clamp(old+deltas[0])+deltas[1])
    merge=clamp(old+clamp(clamp(deltas[0])+deltas[1]))
    assert sequential==32667 and merge==32767
    q=Queue();q.push('wheel',1);z=q.begin('worker');q.push('wheel',1);q.push('wheel',-1)
    assert q.finish(z,'accepted');assert q.begin('timer').payload==(0,0,0,True)
    result=dict(abstract_model_only=True,hardware_verified=False,firmware_generated=False,
      successful_interleaving_cases=count,unknown_and_epoch_cases=rollover,
      capacity_cases=pressure,competing_owner_does_not_spin=True,
      saturation_counterexamples=dict(subtract=[pending,new,subtract],rollback=[old,list(deltas),sequential,merge]),
      required_unproven=['ordered pending event prefix storage','unique per-epoch claim identity','trustworthy acceptance, reject or resolve boundary','scheduler and lifecycle ordering','separate button direct/queued completion contract'])
    print(json.dumps(result,indent=2))
    import sys
    if '--save' in sys.argv:Path(__file__).with_name('contract-results.json').write_text(json.dumps(result,indent=2),encoding='utf8')
if __name__=='__main__':main()
