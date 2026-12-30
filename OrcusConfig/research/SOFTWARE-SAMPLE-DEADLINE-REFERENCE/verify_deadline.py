"""Small causal event test reference, never generates sensor or transport data."""
from dataclasses import replace
import json
from deadline_reference import *
def setup(budget=None,due=115,deadline=125,valid=125,earliest=64):
    if budget is None:budget=ClockBudget(20,2,0,3,32)
    s=Scheduler(budget);slot=Slot(1,1,0,due)
    w=Opportunity(1,1,1,0,deadline,valid,0,True)
    p=StartPermit(slot,1,0,earliest,valid,True,True)
    return s,slot,w,p
def plan(s,slot,w,p,t=0,**kw):return s.consider(slot,w,p,t,source_idle=kw.get('source_idle',True),owner_accepting=kw.get('owner_accepting',True))
def alarm(s,d,w,p,t,source,**kw):return s.alarm(d,w,p,t,source_idle=kw.get('source_idle',True),owner_accepting=kw.get('owner_accepting',True),try_advance=source)
class Source:
    """Mock ONLY known public-contract source interface; does not fabricate
    actual sample data or read any hardware."""
    def __init__(self,result=True):
        self.started=[];self.handoffs=[];self.result=result;self.accept=True
    def start(self,slot):
        self.started.append(slot);return self.result
    def handoff(self,data,now):
        self.handoffs.append((data,now,self.accept));return self.accept
def verify():
    result=[]
    # 1. The reference advances only a nominal input that would not be
    # ready by this qualified deadline. Latest safe alarm uses floor, not
    # round up. Exact source slot acknowledged once, next nominal stays115-grid.
    s,slot,w,p=setup();src=Source()
    decision,a=plan(s,slot,w,p)
    assert decision is Decision.ADVANCE_PLAN and a.latest_us==100 and a.target_us==96 and not a.immediate
    assert s.baseline_due(slot,1)is Decision.NOT_DUE
    assert alarm(s,a,w,p,95,src.start)is Decision.EARLY_ALARM and not src.started
    assert alarm(s,a,w,p,96,src.start)is Decision.STARTED and src.started==[slot]
    ready=SampleReady(slot,112,b'ordinary fixture A')
    assert s.sample_ready(ready,112,src.handoff) and src.handoffs==[(ready,112,True)]
    assert s.baseline_due(slot,115)is Decision.ACCOUNTED and s.advanced is None
    assert s.baseline_due(slot,115)is Decision.ACCOUNTED # duplicate does not reread
    assert s.baseline_due(Slot(1,1,1,230),230)is Decision.BASELINE
    assert s.baseline_due(slot,231)is Decision.STALE_BASELINE
    result.append(dict(case='advance-only exact ordinary slot; latest tick96, data ready112 forwarded now, nominal115 accounted once, next230 unchanged',
                       fixture_deadline=125,latest_bound=a.latest_us,selected_alarm=a.target_us,ordinary_source_ready_handoff=112))
    # 2. Existing normal cadence fits the conservative deadline: no optional
    # advancement or deliberate delay merely to approach the deadline.
    s,slot,w,p=setup(due=100);d,a=plan(s,slot,w,p)
    assert d is Decision.BASELINE_TIMELY and a is None
    assert s.baseline_due(slot,100)is Decision.BASELINE
    result.append(dict(case='timely baseline never rescheduled to chase phase'))
    # 3. Marker missing/stale/superseded, actual source permit absent or busy.
    for why in ('missing','stale','superseded','busy','permit_changed','refused','late'):
        s,slot,w,p=setup();src=Source(result=(why!='refused'));d,a=plan(s,slot,w,p)
        assert d is Decision.ADVANCE_PLAN
        if why=='missing':
            assert plan(s,slot,None,p,30)[0]is Decision.NO_WINDOW
            assert alarm(s,a,w,p,96,src.start)is Decision.IGNORED_ALARM
        elif why=='stale':
            assert alarm(s,a,replace(w,valid_until_us=95),p,96,src.start)is Decision.CANCELED
        elif why=='superseded':
            assert alarm(s,a,replace(w,serial=2),p,96,src.start)is Decision.CANCELED
        elif why=='busy':
            assert alarm(s,a,w,p,96,src.start,owner_accepting=False)is Decision.CANCELED
        elif why=='permit_changed':
            assert alarm(s,a,w,replace(p,serial=2),96,src.start)is Decision.CANCELED
        elif why=='refused':
            assert alarm(s,a,w,p,96,src.start)is Decision.CANCELED and src.started==[slot]
        else:
            assert alarm(s,a,w,p,101,src.start)is Decision.CANCELED
        assert len(src.started)==int(why=='refused')
        assert s.baseline_due(slot,115)is Decision.BASELINE # no sample lost or intentionally deferred
    result.append(dict(case='7 normal stale/missing/change/busy/refusal/late alarm contrasts all preserve original due',contrasts=7))
    # 4. With a 32 us-alarm grid, no legal tick exists in [49,60]. Whole
    # microseconds here are only hypothetical finer verified software API.
    b=ClockBudget(20,2,0,3,32)
    s,slot,w,p=setup(budget=b,due=115,deadline=85,earliest=49,valid=85)
    assert plan(s,slot,w,p)[0]is Decision.NO_QUANTIZED_TIME
    s,slot,w,p=setup(budget=b,due=115,deadline=85,earliest=49,valid=85)
    src=Source();d,a=plan(s,slot,w,p,49);assert d is Decision.ADVANCE_PLAN and a.immediate and a.target_us==49
    assert alarm(s,a,w,p,49,src.start)is Decision.STARTED
    s,slot,w,p=setup(budget=replace(b,alarm_quantum_us=1),due=115,deadline=85,earliest=49,valid=85)
    d,a=plan(s,slot,w,p);assert d is Decision.ADVANCE_PLAN and a.target_us==60
    s,slot,w,p=setup(budget=ClockBudget(20,2,32,3,32),due=115,deadline=125,earliest=65,valid=125)
    assert plan(s,slot,w,p)[0]is Decision.NO_QUANTIZED_TIME
    result.append(dict(case='coarse alarm grid or real clock uncertainty eliminates apparent narrow advance opportunity, not fake precision'))
    # 5. Already accepted advance is not undone by lost markers, late data,
    # owner backpressure or new nominal event. Existing source keeps the data
    # until owner actually accepts. Planner never generates X/Y input.
    s,slot,w,p=setup();src=Source();_,a=plan(s,slot,w,p)
    assert alarm(s,a,w,p,96,src.start)is Decision.STARTED
    assert s.baseline_due(slot,115)is Decision.ACCOUNTED
    actual=SampleReady(slot,150,b'late ordinary fixture')
    src.accept=False
    assert not s.sample_ready(actual,150,src.handoff) and s.advanced is not None
    assert not s.change_mode(1,2,151,source_drained=False)
    src.accept=True
    assert s.sample_ready(actual,152,src.handoff)
    assert src.handoffs==[(actual,150,False),(actual,152,True)] and src.started==[slot]
    assert s.advanced is None and s.change_mode(1,2,153,source_drained=True)
    result.append(dict(case='late accepted advance preserves ordinary input; caller-retained refused data offered intact, never phase-gated'))
    # 6. Mode transition cancels optional uncommitted plan. Actual ordinary
    # epoch drain is a separate prerequisite; stale alarm cannot act in new mode.
    s,slot,w,p=setup();src=Source();_,a=plan(s,slot,w,p)
    assert s.change_mode(2,1,50,source_drained=True)
    assert alarm(s,a,w,p,96,src.start)is Decision.IGNORED_ALARM and not src.started
    new=Slot(2,1,0,115);assert s.baseline_due(new,115)is Decision.BASELINE
    # An invalid prior permit cannot be interpreted as a new independent source.
    s,slot,w,p=setup();src=Source()
    assert plan(s,slot,w,replace(p,independent_same_slot_start=False))[0]is Decision.NO_PERMIT
    assert s.baseline_due(slot,115)is Decision.BASELINE
    result.append(dict(case='mode conversion cancels optional plan / no supported advance API retains ordinary source'))
    # 7. A repeated marker cannot reserve again. No duplicated cause.
    s,slot,w,p=setup();src=Source();_,a=plan(s,slot,w,p)
    assert plan(s,slot,w,p,20)[0]is Decision.NO_WINDOW
    assert alarm(s,a,w,p,96,src.start)is Decision.IGNORED_ALARM and not src.started
    assert s.baseline_due(slot,115)is Decision.BASELINE
    result.append(dict(case='duplicate opportunity invalidates uncommitted optional plan; baseline survives'))
    # 8. Defensive boundary: if actual source violates definitive result
    # prerequisite, double start cannot be proven safe. Do not claim fallback
    # after unknown actual acceptance. Source owner must resolve it.
    s,slot,w,p=setup();src=Source(result=None);_,a=plan(s,slot,w,p)
    assert alarm(s,a,w,p,96,src.start)is Decision.AMBIGUOUS
    assert s.baseline_due(slot,115)is Decision.AMBIGUOUS
    assert not s.change_mode(2,1,116,source_drained=True)
    assert len(src.started)==1
    result.append(dict(case='violated definitive acceptance contract is quarantined to original source recovery, no duplicate capture'))
    # 9. Independently completed genuine ordinary source data may supersede
    # a plan. Do not delay it for the target or plan another acquisition of it.
    s,slot,w,p=setup();src=Source();_,a=plan(s,slot,w,p)
    existing=SampleReady(slot,80,b'actual ordinary completion fixture')
    assert s.sample_ready(existing,80,src.handoff)
    assert s.pending is None and src.handoffs==[(existing,80,True)]
    assert plan(s,slot,replace(w,serial=2),p,81)[0]is Decision.BASELINE_DUE
    assert alarm(s,a,w,p,96,src.start)is Decision.IGNORED_ALARM and not src.started
    result.append(dict(case='ordinary actual data-ready before optional alarm supersedes reservation without any delay or duplicate source start'))
    return dict(cases=result,case_count=len(result),qualified_source_and_service_deadline_fixture_only=True,
                same_clock_fixture=True,physical_latency_observed=False,real_device_access=False,firmware_generated=False)
if __name__=='__main__':print(json.dumps(verify(),indent=2,sort_keys=True))


