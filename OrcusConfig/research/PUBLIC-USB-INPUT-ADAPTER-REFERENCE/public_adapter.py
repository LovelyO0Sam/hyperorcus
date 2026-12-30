"""Public Zephyr ordinary USB class adapter reference, software event only.

No USB access. Uses existing OrdinaryInputService as sole logical FIFO. This
adapter owns ONE transfer lease; public class request status and actual buffer
release are separate from host consumption. A private app-built class, normal
compliant descriptors, and conforming driver are prerequisites.
"""
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
import hashlib,sys
HERE=Path(__file__).resolve().parent; R=HERE.parent
PINS={
 'ORDINARY-INPUT-SERVICE-REFERENCE/service_reference.py':'1dca907191eb325943128cfa91c33908fd389dbb4e8d06a9567468527f2487f9',
 'ORDINARY-INPUT-SERVICE-REFERENCE/evidence.json':'fcf8e6ecdf3bf203628258b5eca0810274548c5d5cac22d52888e6f5219adc2f',
 'W160-LAB/event_reference.py':'03da4c0ad0c607709fce28273fddc2355c94ce14cb791b60370fa1a8cf687a2b',
 'RECEIVER-BUFFER-LIFETIME-DETAIL/README.md':'a7a0d955a0dba722d1ca1a224067e780aa2c8226b1915661a507190ed2f543ee',
 'RECEIVER-BUFFER-LIFETIME-DETAIL/native-evidence.json':'3e82c8217df204979da6c3784f2344f9124f27068493e43af2dea39f14a66ded',
 'STOCK-ORDINARY-USB-PROVENANCE/REPORT.md':'2959002b3cf01b3597350c6ba633baea26a51e896fd011018432ae746c2d0bf1'}
for f,h in PINS.items():
    if hashlib.sha256((R/f).read_bytes()).hexdigest()!=h:raise RuntimeError('audited prior file changed: '+f)
sys.path.insert(0,str(R/'ORDINARY-INPUT-SERVICE-REFERENCE'))
from service_reference import OrdinaryInputService,Token,Opportunity,Submit,AcceptedEightByte,OrdinaryEvent,Intake

class LinkResult(Enum):
    SUCCESS='driver transfer status zero'
    UNCERTAIN='driver error, actual delivery not proved'

@dataclass(frozen=True)
class Lease:
    # handle stands for allocated class net_buf, not a physical address.
    handle:int;token:Token;payload:bytes

@dataclass(frozen=True)
class ReleasedEvent:
    token:Token;handle:int;err:int;buffer_freed:bool
    @property
    def link_result(self):return LinkResult.SUCCESS if self.err==0 else LinkResult.UNCERTAIN

class PublicClassAdapter:
    """Caller must provide one serialized owner and actual own public class.
    Driver request callback only snapshots one event, frees that matched
    buffer, and notifies owner without waiting or submitting in callback.
    No guessed private driver/resource interfaces. A conforming driver must
    deliver each accepted descriptor's release once, and never later issue
    another raw-pointer callback for that freed lease. Public API otherwise
    cannot distinguish a recycled pointer's raw stale event.
    """
    def __init__(self,port):
        self.port=port;self.epoch=0;self.active=False;self.credit=False
        self.lease=None;self.mailbox=None;self.pending_settle=None;self.submitting=False
        self.quarantined=False;self.unresolved=False;self.bad=0
        self.capacity_serial=-1
    def start_epoch(self,epoch,class_active):
        if class_active is not True or epoch<=self.epoch or self.active or self.lease or self.mailbox or self.pending_settle or self.quarantined or self.unresolved:return False
        self.epoch=epoch;self.active=True;self.credit=True;self.capacity_serial=-1
        # Local eligibility for sole owner to TRY enqueue, not actual USB IN.
        return True
    def close(self,outer_result):
        # Disable/dequeue result and iface_ready false are NOT a release fence.
        self.active=False;self.credit=False
    def capacity_event(self,epoch,serial,qualified):
        # Additional, independently qualified source-level capacity event.
        # Generic Zephyr HID API has no universal independent pool-ready
        # callback. The application must actually provide it, or wait safely.
        if qualified is not True or epoch!=self.epoch or serial<=self.capacity_serial:return False
        self.capacity_serial=serial
        if not self.active or self.lease or self.mailbox or self.pending_settle or self.quarantined or self.unresolved:return False
        self.credit=True;return True
    def eligible(self):
        return (self.active and self.credit and not self.lease and not self.mailbox and
                not self.pending_settle and not self.submitting and not self.quarantined and not self.unresolved)
    def offer(self,token,payload,t):
        assert isinstance(token,Token) and token.epoch==self.epoch
        assert type(payload)is bytes and len(payload)==8 and self.eligible()
        self.credit=False
        handle=self.port.alloc(payload) # controller-owned COPY; no borrowed source buffer
        if handle is None:return Submit.REJECTED
        self.lease=Lease(handle,token,payload) # bind BEFORE handing to driver
        self.submitting=True
        try:result=self.port.enqueue(handle,self.request,t)
        finally:self.submitting=False
        assert isinstance(result,Submit)
        if result is Submit.REJECTED:
            # Public normal error means not accepted, so local caller releases.
            # If driver contradicted with callback, never double free/reuse.
            if self.mailbox is not None:
                self.quarantined=True;self.unresolved=True
                # No trusted terminal if acceptance/release claims conflict.
                self.mailbox=None
                return Submit.UNKNOWN
            if self.port.free(handle):self.lease=None
            else:self.quarantined=True
        elif result is Submit.UNKNOWN:
            # No normal documented tri-state return; a broken/ambiguous
            # integration must keep exact lease pending, not free or replay.
            self.unresolved=True
        return result
    def request(self,class_key,ep,handle,err):
        # Simulated class API .request(c_data, buf, err). No reentry of logical
        # owner. handle is used only while the current lease is still alive.
        l=self.lease
        if (class_key!=self.port.class_key or ep!=self.port.in_ep or
                l is None or l.handle!=handle or self.mailbox is not None or self.quarantined):
            self.bad+=1;return False
        # Snapshot token/status BEFORE freeing: never dereference buffer after
        # transfer release. Do not post raw pointer as sole event identity.
        token=l.token
        ok=self.port.free(handle)
        self.mailbox=ReleasedEvent(token,handle,err,ok)
        if not ok:self.quarantined=True
        return True
    def take(self):
        # Only source owner worker, AFTER enqueue returned, may consume.
        if self.submitting or self.mailbox is None or self.pending_settle is not None:return None
        n=self.mailbox;self.mailbox=None;self.pending_settle=n
        l=self.lease;assert l is not None and l.token==n.token and l.handle==n.handle
        if n.buffer_freed:self.lease=None
        else:self.quarantined=True
        return n
    def settled(self,event,exact_link_retired):
        # Storage and report ownership are separate dimensions.
        if event is not self.pending_settle or event.token.epoch!=self.epoch or not isinstance(exact_link_retired,bool):raise ValueError('owner must match terminal')
        self.pending_settle=None;self.unresolved=not exact_link_retired
        if self.active and event.buffer_freed and exact_link_retired and not self.quarantined and self.lease is None and self.mailbox is None:
            self.credit=True # normal fresh local ability to attempt, not PHY slot or host ACK
        else:self.credit=False

class OwnerBridge:
    """Pure software integration for direct ordinary 8K service only.
    All operations serialized in the application event worker; no real driver
    calls or actual physical timing. Existing owner remains the sole FIFO.
    Its legacy 'delivered' status means LINK transfer success in this adapter,
    never host application consumption. No host-delivered counter exposed.
    Rate/phase/cadence control stays outside this adapter, untouched.
    """
    def __init__(self,port,capacity=4,*,class_active):
        self.service=OrdinaryInputService(8000,capacity,diagnostic_capacity=32)
        self.adapter=PublicClassAdapter(port);assert self.adapter.start_epoch(self.service.epoch,class_active)
        self.serial=0;self.link_success_count=0;self.failed_link_status=0
        self.last_event=None;self.attempts=[]
    @property
    def queue(self):return self.service.owner.transport.queue
    @property
    def current(self):return self.service.current_token
    def intake(self,event,t):
        result=self.service.intake(event,t)
        if result is Intake.ACCEPTED:self.pump(t)
        return result
    def pump(self,t):
        s=self.service.owner.transport
        if not self.queue or self.current is not None or s.terminal_unknown or not self.adapter.eligible():return False
        r=self.queue[0];token=Token(self.service.epoch,r.seq,s.next_attempt)
        outcome=self.adapter.offer(token,r.payload,t)
        self.serial+=1
        self.service.service(Opportunity(self.service.epoch,self.service.generation,self.serial,'qualified_direct_ready',True),t,outcome)
        assert s.next_attempt==token.attempt+1
        assert (self.current==token) == (outcome is not Submit.REJECTED)
        self.attempts.append((t,token,outcome))
        return True
    def handle(self,t):
        event=self.adapter.take()
        if event is None:return False
        return self.accept_copied_event(event,t)
    def accept_copied_event(self,event,t):
        # Stale already-copied notifications after descriptor reuse cannot
        # consume a new head; raw-pointer duplicate after free is a driver
        # contract violation not silently "fixed" with a new token.
        if event is not self.adapter.pending_settle or event.token!=self.current:return False
        self.last_event=event
        if event.link_result is LinkResult.SUCCESS:
            ok=self.service.terminal(event.token,'delivered',t)
            assert ok
            self.link_success_count+=1
        else:
            self.service.terminal(event.token,'unknown',t)
            self.failed_link_status+=1
            ok=False
        self.adapter.settled(event,ok)
        self.pump(t) # at most one next attempt at this actual worker event
        return True
    def capacity_event(self,epoch,serial,t,*,qualified):
        if not self.adapter.capacity_event(epoch,serial,qualified):return False
        self.pump(t);return True
    def stop(self,t,outer_result):
        self.adapter.close(outer_result);self.service.interrupt(t)
    def restart_drained(self,new_epoch,t,*,source_quiescent,authoritative_neutral,class_active):
        if class_active is not True or self.adapter.lease or self.adapter.mailbox or self.adapter.pending_settle or self.adapter.quarantined or self.adapter.unresolved:return False
        if not self.service.finish_transition(new_epoch,t,source_quiescent=source_quiescent,authoritative_neutral=authoritative_neutral):return False
        assert self.adapter.start_epoch(new_epoch,class_active)
        return True
    def snapshot(self):
        return dict(epoch=self.service.epoch,logical_queue=[(r.seq,r.payload.hex())for r in self.queue],
            current=None if self.current is None else vars(self.current),lease=None if self.adapter.lease is None else vars(self.adapter.lease.token),
            unverified_delivery=self.service.owner.transport.terminal_unknown,
            adapter_quarantined=self.adapter.quarantined,local_eligible=self.adapter.eligible(),
            link_success_count=self.link_success_count,driver_error_count=self.failed_link_status,
            host_consumption='not observed')

