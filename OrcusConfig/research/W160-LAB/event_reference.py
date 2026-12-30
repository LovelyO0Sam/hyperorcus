"""Pure event-stream reference; no real timer, driver, HID, radio, or firmware.
A single serialized ordinary owner sees immutable reports and documented ready/
terminal notifications. Absolute same-clock ticks model independent cadence.
Phase metadata only annotates; it never gates ordinary input or report attempts.
"""
from dataclasses import dataclass
from collections import deque

@dataclass(frozen=True)
class Report:
    seq:int;buttons:int;x:int;y:int;wheel:int
    def __post_init__(self):
        assert self.seq>=0 and 0<=self.buttons<=31 and -32768<=self.x<=32767 and -32768<=self.y<=32767 and -127<=self.wheel<=127

class Reference:
    def __init__(self,capacity=4):
        self.capacity=capacity;self.queue=deque();self.inflight=None
        self.epoch=1;self.active=True;self.ready=False;self.ready_seq=-1
        self.next_seq=0;self.now=0;self.attempts=[];self.completed=[];self.trace=[]
        self.terminal_unknown=False;self.phase_serial=None;self.deadline=None
        # Illustrative nominal W159 branches; independent absolute times, not
        # instructions to write device registers or change actual scan cadence.
        self.periods={'maintenance':920,'wheel':115}
        self.next_tick=dict(self.periods);self.ticklog=[];self.tick_miss={'maintenance':0,'wheel':0}
    def advance(self,t):
        assert isinstance(t,int) and t>=self.now;self.now=t
    def phase_hint(self,epoch,serial,stamp,t,qualified=True):
        self.advance(t)
        # No phase input can touch queue, native cadence or ordinary readiness.
        if epoch!=self.epoch or not self.active or not qualified or not (stamp<=t<stamp+125) or (self.phase_serial is not None and serial!=self.phase_serial+1):
            self.phase_serial=None;self.deadline=None;return False
        self.phase_serial=serial;self.deadline=stamp+125;return True
    def phase_opportunity(self):
        # Same monotonic time. Absent/stale means no comparison, not a delay.
        return self.deadline if self.deadline is not None and self.now<self.deadline else None
    def tick(self,kind,t):
        self.advance(t);due=self.next_tick[kind];period=self.periods[kind]
        if t<due:return False
        skipped=(t-due)//period;self.tick_miss[kind]+=skipped
        self.ticklog.append((kind,due+skipped*period,t));self.next_tick[kind]=due+(skipped+1)*period
        # Exactly one actual execution marker; skipped ticks are not replayed.
        return True
    def publish(self,report,t,adapter_accept=True):
        self.advance(t)
        # Backpressure: source retains refused event; no later event may overtake.
        # Model assumes a documented source-level ownership/ordinal contract.
        if not self.active or report.seq!=self.next_seq or len(self.queue)>=self.capacity:return False
        self.queue.append(report);self.next_seq+=1
        self._attempt(adapter_accept);return True
    def transport_ready(self,epoch,serial,t,adapter_accept=True):
        self.advance(t)
        if not self.active or epoch!=self.epoch or self.terminal_unknown or serial<=self.ready_seq:return False
        self.ready_seq=serial;self.ready=True;self._attempt(adapter_accept);return True
    def _attempt(self,adapter_accept):
        if not self.active or not self.ready or self.inflight is not None or self.terminal_unknown or not self.queue:return False
        report=self.queue[0];self.ready=False
        self.attempts.append((self.now,report.seq,adapter_accept,self.phase_opportunity()))
        if adapter_accept:self.inflight=(self.epoch,report)
        return adapter_accept
    def terminal(self,epoch,seq,status,t,ready_serial=None,adapter_accept=True):
        self.advance(t)
        if self.inflight is None or (epoch,seq)!=(self.inflight[0],self.inflight[1].seq):return False
        # Adapter's real completion identity and definitive outcome required.
        if status=='unknown':self.terminal_unknown=True;self.ready=False;return False
        if status not in ('delivered','not-delivered'):return False
        report=self.inflight[1];assert self.queue and self.queue[0] is report
        if status=='delivered':self.completed.append(self.queue.popleft())
        # A proven not-delivered terminal retains the exact old FIFO head.
        # No attempt until an explicit fresh trustworthy ready event.
        self.inflight=None;self.terminal_unknown=False;self.ready=False
        if ready_serial is not None and ready_serial>self.ready_seq and self.active and epoch==self.epoch:
            self.ready_seq=ready_serial;self.ready=True;self._attempt(adapter_accept)
        return True
    def stop(self,t):
        self.advance(t);self.active=False;self.ready=False;self.phase_serial=None;self.deadline=None
        # Do not mutate/drop old pending or in-flight input, or invent cancellation.
    def resume(self,new_epoch,t):
        self.advance(t)
        # This reference only knows a drained transition. Real cancellation or
        # carry policies must be explicit; unknown state blocks experimental mode.
        if self.active or self.queue or self.inflight is not None or self.terminal_unknown or new_epoch<=self.epoch:return False
        self.epoch=new_epoch;self.active=True;self.ready=False;self.ready_seq=-1
        self.phase_serial=None;self.deadline=None;return True


def tests():
    cases=[]
    def rec(name):cases.append(name)
    # Key cause: independent real ready event at190, after rejected125 attempt,
    # before next software opportunity250. No new motion is required or faked.
    r=Reference();a=Report(0,1,3,-2,-1)
    assert r.phase_hint(1,10,125,125)
    assert r.transport_ready(1,0,125);assert r.publish(a,125,False)
    assert r.attempts==[(125,0,False,250)] and r.inflight is None and list(r.queue)==[a]
    assert r.transport_ready(1,1,190);assert r.attempts[-1]==(190,0,True,250)
    assert r.terminal(1,0,'delivered',250) and r.completed==[a]
    assert 250-190==60;rec('qualified_ready_fixture_before_deadline_submits_at_190_not_next_tick_250_no_new_input')
    # If the endpoint is already genuinely ready, motion or click never waits
    # for phase/next marker, even with invalid marker, late timestamps or idle.
    for marker in ('absent','expired','duplicate','lost'):
        r=Reference()
        if marker=='expired':assert r.phase_hint(1,1,0,0)
        if marker=='duplicate':assert r.phase_hint(1,1,0,0);assert not r.phase_hint(1,1,0,1)
        if marker=='lost':assert r.phase_hint(1,1,0,0);assert not r.phase_hint(1,3,125,125)
        assert r.transport_ready(1,0,191);assert r.publish(a,192)
        assert r.attempts[-1]==(192,0,True,None);assert r.terminal(1,0,'delivered',250)
    rec('absent_expired_duplicate_lost_marker_does_not_delay_or_drop_ordinary_input')
    # Keep press, wheel/motion, release, opposite signed wheel in source FIFO.
    r=Reference(capacity=3);events=[Report(0,1,0,0,0),Report(1,1,32767,-32768,-127),Report(2,0,0,0,0),Report(3,0,-5,8,127)]
    assert r.transport_ready(1,0,1);assert r.publish(events[0],2)
    assert r.publish(events[1],3) and r.publish(events[2],4)
    assert not r.publish(events[3],5) and not r.publish(Report(4,0,7,8,0),6)
    assert r.terminal(1,0,'delivered',7,1) and r.inflight==(1,events[1])
    assert not r.terminal(1,0,'delivered',8,2)
    assert r.publish(events[3],9)
    assert r.terminal(1,1,'delivered',10,2);assert r.terminal(1,2,'delivered',11,3);assert r.terminal(1,3,'delivered',12)
    assert r.completed==events and not r.queue;rec('single_fifo_press_motion_wheel_release_signed_extreme_backpressure_and_duplicate_completion')
    # Rejected attempt/known not delivered remains exact old report, duplicate
    # ready or future source event cannot manufacture repeated attempts.
    r=Reference();assert r.transport_ready(1,0,10)
    assert r.publish(a,11,False);assert not r.transport_ready(1,0,12)
    b=Report(1,0,-3,9,1);assert r.publish(b,13);assert len(r.attempts)==1
    assert r.transport_ready(1,1,14);assert r.terminal(1,0,'not-delivered',15)
    assert len(r.attempts)==2;assert r.transport_ready(1,2,16);assert r.terminal(1,0,'delivered',17,3)
    assert r.inflight==(1,b);assert r.terminal(1,1,'delivered',18);assert r.completed==[a,b]
    rec('explicit_ready_wake_retains_old_head_and_one_attempt_per_event')
    # Ambiguous completion does not guess delivery or retry/remove old owner.
    r=Reference();assert r.transport_ready(1,0,10);assert r.publish(a,11)
    assert not r.terminal(1,0,'unknown',12);assert not r.transport_ready(1,1,13)
    assert r.inflight==(1,a) and list(r.queue)==[a] and len(r.attempts)==1
    assert r.terminal(1,0,'delivered',14) and r.completed==[a]
    rec('ambiguous_terminal_preserves_owner_and_no_retry')
    # Mode/stop cannot inherit an old pending descriptor, and idle/wake does not
    # require phase acquisition. Only proven ordinary drain permits transition.
    r=Reference();assert r.transport_ready(1,0,1);assert r.publish(a,2);r.stop(3)
    assert not r.resume(2,4);assert not r.transport_ready(1,1,5)
    assert r.terminal(1,0,'delivered',6);assert r.resume(2,7)
    assert not r.transport_ready(1,1,8);assert r.transport_ready(2,0,9)
    assert r.publish(b,10);assert r.attempts[-1]==(10,1,True,None);assert r.terminal(2,1,'delivered',11)
    rec('stop_resume_epoch_old_callback_is_not_new_owner_no_phase_wait')
    # Fixed absolute maintenance/wheel cadence independent of phase hints and
    # ordinary input. No artificial scanning of skipped opportunities.
    def cadence(phase):
        r=Reference();events=[(i,'wheel')for i in range(115,1841,115)]+[(920,'maintenance'),(1840,'maintenance')]
        if phase:events +=[(120,'hint'),(249,'bad'),(500,'bad'),(1500,'hint')]
        for t,k in sorted(events):
            if k=='hint':r.phase_hint(1,t,t,t)
            elif k=='bad':r.phase_hint(1,0,t,t,False)
            else:assert r.tick(k,t)
        return r.ticklog
    assert cadence(False)==cadence(True)
    r=Reference();assert r.tick('wheel',350);assert r.tick_miss['wheel']==2 and r.ticklog==[('wheel',345,350)] and r.next_tick['wheel']==460
    rec('fixed_independent_cadence_phase_interruptions_and_late_tick_no_fake_replay')
    # Explicit readiness after a missed software opportunity is still immediate;
    # ready at251, not the next marker375. This is not a measured USB transfer.
    r=Reference();assert r.phase_hint(1,1,125,125);assert r.publish(a,130)
    assert r.transport_ready(1,0,251);assert r.attempts[-1]==(251,0,True,None)
    assert r.terminal(1,0,'delivered',375);rec('late_ready_after_opportunity_submits_now_not_at_next_marker')
    return {'model_only':True,'device_adapter_present':False,'clock':'deterministic supplied monotonic integer us',
            'case_count':len(cases),'cases':cases,'illustrative_transport_ready_t_us':190,'illustrative_old_next_tick_us':250,
            'illustrative_earlier_software_attempt_us':60,'physical_delay_measured':False}

