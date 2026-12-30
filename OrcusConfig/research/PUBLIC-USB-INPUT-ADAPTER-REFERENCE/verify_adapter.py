"""Normal deterministic source/transport events. Fake class port, no HID/device."""
from public_adapter import *
import json
from dataclasses import dataclass
class FakePort:
    class_key='own ordinary class';in_ep='own interrupt IN'
    def __init__(self):
        self.owned=False;self.claimed=False;self.payload=None
        self.alloc_fails=False;self.offer_result=Submit.ACCEPTED
        self.early=None;self.free_fails=False
        self.frees=0;self.free_attempts=0;self.calls=[];self.callback=None
    def alloc(self,payload):
        if self.alloc_fails:return None
        assert not self.owned and not self.claimed
        self.owned=True;self.payload=bytes(bytearray(payload)) # distinct immutable test copy
        return 1 # deliberately reused descriptor handle only after confirmed free
    def enqueue(self,handle,query,t):
        assert handle==1 and self.owned and not self.claimed
        self.calls.append((t,self.payload.hex(),self.offer_result.value))
        if self.offer_result is not Submit.REJECTED:self.claimed=True;self.callback=query
        if self.early is not None:
            err=self.early;self.early=None;self.complete(err)
        return self.offer_result
    def complete(self,err):
        assert self.claimed and self.owned
        self.claimed=False
        return self.callback(self.class_key,self.in_ep,1,err)
    def free(self,handle):
        self.free_attempts+=1
        assert handle==1 and self.owned and not self.claimed
        if self.free_fails:return False
        self.owned=False
        self.frees+=1;self.payload=None
        return True
def event(e,ordinal,kind,**kw):return OrdinaryEvent(e,ordinal,kind,**kw)
def check():
    results=[]
    # 1. Same serialized owner dispatches next known head only after exact
    # normal request/free, without waiting for a clock/phase. Pending source
    # cannot overwrite driver-owned private copy.
    p=FakePort();b=OwnerBridge(p,class_active=True)
    assert b.intake(event(1,0,'wheel',wheel=-1),10)is Intake.ACCEPTED
    saved=p.payload
    assert b.intake(event(1,1,'buttons',buttons=1),12)is Intake.ACCEPTED
    assert b.intake(event(1,2,'motion',x=7,y=-9),15)is Intake.ACCEPTED
    assert len(p.calls)==1 and p.payload==saved and p.claimed
    t=42;assert p.complete(0) and p.frees==1
    assert len(p.calls)==1 # callback only posted event; no nested sender
    assert b.handle(t) and p.calls[-1][0]==t
    # Actual saved notification is copied token, not only ptr; raw pointer
    # intentionally reused by fake backend after prior successful free.
    old=b.last_event;new_token=b.current
    assert old.handle==1 and p.owned and new_token!=old.token
    assert not b.accept_copied_event(old,43) and b.current==new_token
    assert not b.accept_copied_event(ReleasedEvent(new_token,1,0,True),43) and p.claimed # not mailbox-owned
    assert p.complete(0) and b.handle(52)
    assert p.complete(0) and b.handle(60)
    assert b.link_success_count==3 and len(b.queue)==0 and p.frees==3
    results.append(dict(case='ordinary queued wheel/press/XY, exact free then same-worker next attempt, stale copied event rejected',attempt_times=[r[0]for r in p.calls],final=b.snapshot()))
    # 2. Driver can claim immediately. Matching callback before enqueue
    # returns is captured because token was installed first; owner applies
    # terminal only after exact acceptance was committed.
    p=FakePort();p.early=0;b=OwnerBridge(p,class_active=True)
    assert b.intake(event(1,0,'wheel',wheel=1),4)is Intake.ACCEPTED
    assert p.frees==1 and b.current is not None and b.link_success_count==0
    assert b.handle(4) and b.link_success_count==1 and b.current is None and not b.queue
    results.append(dict(case='normal early driver request before enqueue returns; deferred token processing, one buffer free',final=b.snapshot()))
    # 3. Outer disable success is NOT fence. The report/data remains
    # outstanding until actual class request. Error release frees storage
    # but cannot infer not-transmitted or drop old logical report.
    p=FakePort();b=OwnerBridge(p,class_active=True)
    assert b.intake(event(1,0,'wheel',wheel=1),10)is Intake.ACCEPTED
    token=b.current;copy=p.payload;b.stop(11,outer_result=0)
    assert p.owned and p.claimed and p.payload==copy and p.frees==0
    assert b.current==token and not b.restart_drained(2,12,source_quiescent=True,authoritative_neutral=True,class_active=True)
    assert p.complete(-5) and b.handle(13)
    assert not p.owned and p.frees==1 and b.current==token
    assert b.service.owner.transport.terminal_unknown and not b.restart_drained(2,14,source_quiescent=True,authoritative_neutral=True,class_active=True)
    assert len(p.calls)==1 and len(b.queue)==1 and b.link_success_count==0
    results.append(dict(case='outer disable return0 does not free; error request frees memory but leaves logical transfer uncertain',final=b.snapshot()))
    # 4. Definitive allocation failure then definitive enqueue refusal:
    # no immediate retry, any locally allocated descriptor freed once.
    # Only independently qualified app capacity event can reopen a try.
    p=FakePort();p.alloc_fails=True;b=OwnerBridge(p,class_active=True)
    assert b.intake(event(1,0,'wheel',wheel=-1),1)is Intake.ACCEPTED
    assert b.current is None and len(b.queue)==1 and len(p.calls)==0
    assert not b.pump(2)
    p.alloc_fails=False;p.offer_result=Submit.REJECTED
    assert b.capacity_event(1,1,3,qualified=True) and p.frees==1 and b.current is None
    assert not b.capacity_event(1,1,4,qualified=True) and not b.pump(4)
    p.offer_result=Submit.ACCEPTED
    assert b.capacity_event(1,2,5,qualified=True) and b.current is not None
    assert p.complete(0) and b.handle(9)
    assert len(p.calls)==2 and p.frees==2 and b.link_success_count==1 and not b.queue
    results.append(dict(case='allocation/submit definitive rejection, exact source head retained; qualified capacity retry only',final=b.snapshot()))
    # 5. Transfer status zero and buffer free failure are independent:
    # logical report can retire for successful link result, but no buffer
    # reuse or next attempt while release is unconfirmed.
    p=FakePort();b=OwnerBridge(p,class_active=True)
    assert b.intake(event(1,0,'motion',x=1,y=2),10)is Intake.ACCEPTED
    assert b.intake(event(1,1,'wheel',wheel=-1),12)is Intake.ACCEPTED
    p.free_fails=True
    assert p.complete(0) and b.handle(20)
    assert p.owned and not p.claimed and p.frees==0 and p.free_attempts==1
    assert b.link_success_count==1 and len(b.queue)==1 and b.current is None
    assert b.adapter.quarantined and not b.capacity_event(1,1,21,qualified=True)
    assert len(p.calls)==1
    results.append(dict(case='successful driver transfer but free fails; logical retirement not storage reuse',final=b.snapshot()))
    # 6. Successful delayed exact terminal can drain a stopped connection;
    # new epoch only after old lease and owner queue fully settled.
    p=FakePort();b=OwnerBridge(p,class_active=True)
    assert b.intake(event(1,0,'wheel',wheel=1),1)is Intake.ACCEPTED
    b.stop(2,0);assert not b.restart_drained(2,3,source_quiescent=True,authoritative_neutral=True,class_active=True)
    assert p.complete(0) and b.handle(4);old=b.last_event
    assert b.restart_drained(2,5,source_quiescent=True,authoritative_neutral=True,class_active=True)
    assert b.intake(event(2,0,'wheel',wheel=-1),6)is Intake.ACCEPTED
    assert not b.accept_copied_event(old,7) and b.current.epoch==2
    assert p.complete(0) and b.handle(8) and b.link_success_count==2
    results.append(dict(case='old delayed request drains exact stopped epoch; copied stale event not new lease after restart',final=b.snapshot()))
    return dict(cases=results,case_count=len(results),no_device=True,no_firmware=True,
      fixture_clock_not_physical=True,host_delivery_not_measured=True,compiled_C=False)
if __name__=='__main__':print(json.dumps(check(),indent=2,sort_keys=True))

