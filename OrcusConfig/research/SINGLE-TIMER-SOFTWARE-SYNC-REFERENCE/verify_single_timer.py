"""Reference single-timer tests; public software contract only, no firmware."""
from single_timer import *
class Source:
    def __init__(self):
        self.motion_events=[];self.maintenance_events=[];self.wheel_events=[]
        self.advance_events=[];self.handoffs=[];self.accept=True;self.advance_result=True;self.busy=False
    def motion(self,slot,now):self.motion_events.append((slot.ordinal+1,now,self.busy))
    def advance(self,slot,now):self.advance_events.append((slot.ordinal+1,now));return self.advance_result
    def maintenance(self,i,now):self.maintenance_events.append((i,now))
    def wheel(self,i,now):self.wheel_events.append((i,now))
    def handoff(self,data,now):self.handoffs.append((data,now,self.accept));return self.accept
def supported():return TimerContract(True,True,True,True,True,20,12)
def normal(selector=1,budget=None,contract=None):
    return SingleTimerMux(budget or ClockBudget(20,2,0,3,1),contract or supported(),Cadence(wheel_selector=selector))
def offer8(m,src):
    assert m.i==8 and m.now==805
    w=Opportunity(1,1,1,805,925,925,0,True)
    p=StartPermit(m.slot,1,805,840,920,True,True)
    d,a=m.offer_plan(w,p,805,source_idle=True,owner_accepting=True)
    assert d is Decision.ADVANCE_PLAN and a.target_us==900
    return w,p,a
def first7(m,src):
    for i in range(1,8):
        assert m.arm.due_us==115*i
        m.wake(115*i,src)
def verify():
    res=[]
    prior=json.loads((R/'W159-LAB/evidence.json').read_text(encoding='utf-8-sig'))
    for selector in (0,1,3):
        m=normal(selector);src=Source()
        for i in range(1,25):
            assert m.arm.due_us==115*i
            m.wake(115*i,src)
        e=next(x for x in prior['cadence_native']if x['threshold_fixture']==8 and x['profile_field_selector_fixture']==selector)
        assert [x[0]for x in src.motion_events]==e['motion_dispatch_ordinals']
        assert [x[0]for x in src.maintenance_events]==e['maintenance_ordinals']
        assert [x[0]for x in src.wheel_events]==e['wheel_scan_ordinals']
        for i in range(1,25):
            order=[x['kind']for x in m.events if x['ordinal']==i]
            assert order==['motion']+(['maintenance']if i%8==0 else[])+(['wheel']if i%m.cadence.wheel_every==0 else[])
        assert not any(m.missed.values())
    res.append(dict(case='no alignment: three known branch cadence sequences match W159 native ordinal evidence (24 per branch); exact simultaneous order'))
    # 2. Advance motion in slot8 before its normally co-due maintenance/wheel.
    # Other lanes retain the exact same nominal due, no extra timer resource.
    m=normal(1);src=Source();first7(m,src);old_arm=m.arm
    w,p,a=offer8(m,src);assert old_arm.due_us==920 and m.arm.due_us==900
    assert m.wake(900,src,fresh_opportunity=w,fresh_permit=p)is Decision.STARTED
    assert src.advance_events==[(8,900)] and m.arm.due_us==920
    m.wake(920,src,hint=old_arm)
    assert [e['kind']for e in m.events if e['nominal_us']==920]==['advance','motion_accounted','maintenance','wheel']
    assert [x[0]for x in src.motion_events]==list(range(1,8)) and src.maintenance_events==[(8,920)] and src.wheel_events==[(8,920)]
    assert m.arm.due_us==1035
    # Even late data are source-owned immediately; no synthetic phase gate.
    ready=SampleReady(a.slot,940,b'ordinary late source fixture')
    assert m.sample_ready(ready,940,src) and src.handoffs==[(ready,940,True)]
    m.wake(1035,src);assert src.motion_events[-1][0]==9 and not any(m.missed.values())
    res.append(dict(case='advance slot8 only at900; maintenance/wheel920 unchanged; late ready940 handoff; next1035 unchanged',
      fixture_arms=[x.due_us for x in list(m.arms)[-5:]],fixture_link_latency_not_measured=True))
    # 3. Optional deadline close to normal base is clipped by bounded worker
    # dispatch/rearm guard. This is a conservative earlier target, not a gap
    # measured in ORCUS; no new permission is implied.
    m=normal();src=Source();first7(m,src)
    w=Opportunity(1,1,1,805,944,944,0,True)
    p=StartPermit(m.slot,1,805,840,940,True,True)
    d,a=m.offer_plan(w,p,805,source_idle=True,owner_accepting=True)
    assert d is Decision.ADVANCE_PLAN and a.target_us==908 # 920-12, not 919
    assert m.wake(908,src,fresh_opportunity=w,fresh_permit=p)is Decision.STARTED
    m.wake(920,src);assert src.maintenance_events==[(8,920)] and src.wheel_events==[(8,920)]
    res.append(dict(case='optional dispatch bound clips latest start to leave fixed normal lane deadline'))
    # 4. Ordinary fallback on new/missing opportunity, busy/refused, late
    # raw hint and duplicate scheduled one-shot callbacks.
    for why in ('missing','changed','busy','refused','late'):
        m=normal(1);src=Source();first7(m,src);w,p,a=offer8(m,src);stale=m.arm
        if why=='missing':m.wake(900,src)
        elif why=='changed':m.wake(900,src,fresh_opportunity=replace(w,serial=2),fresh_permit=p)
        elif why=='busy':m.wake(900,src,fresh_opportunity=w,fresh_permit=p,owner_accepting=False)
        elif why=='refused':
            src.advance_result=False;m.wake(900,src,fresh_opportunity=w,fresh_permit=p)
        else:m.wake(915,src,fresh_opportunity=w,fresh_permit=p)
        before=len(m.events)
        m.wake(916,src,hint=stale) # old compare callback just wakes worker; no work actually due
        assert len(m.events)==before
        m.wake(920,src,hint=stale)
        assert [e['kind']for e in m.events if e['nominal_us']==920]==['motion','maintenance','wheel']
        n=len(m.events);m.wake(920,src,hint=stale);assert len(m.events)==n
        assert len(src.advance_events)==int(why=='refused') and m.arm.due_us==1035
    res.append(dict(case='five normal cancel/busy/refusal/late cases: duplicate/stale timer wake does not execute twice; all three due lanes preserved'))
    # 5. Existing ordinary motion can be busy; it still receives its ordinary
    # nominal call, maintenance and wheel unaffected. No optional source retry.
    m=normal(1);src=Source();first7(m,src);src.busy=True;m.wake(920,src)
    assert src.motion_events[-1]==(8,920,True) and src.maintenance_events==[(8,920)] and src.wheel_events==[(8,920)]
    res.append(dict(case='normal motion busy does not suppress co-due maintenance/wheel'))
    # 6. Source without precise ordinary authorized timer contract is untouched:
    # 115 not a 32us grid multiple, no compare/rounded substitute.
    m=normal(budget=ClockBudget(20,2,0,3,32));src=Source()
    assert not m.enabled and m.arm is None and m.wake(115,src)is Decision.BASELINE and not src.motion_events
    m=normal(contract=replace(supported(),authorized_and_source_owned=False));assert not m.enabled and m.arm is None
    res.append(dict(case='coarse 32us or unverified timer ownership refuses mux entirely; original source retains cadence'))
    # 7. Late worker cannot reconstruct historical physical wheel scans. Run
    # latest due per lane once (explicit reference policy) and report misses;
    # no optional sync after overrun or shift of future grid.
    m=normal(0);src=Source();m.wake(350,src)
    assert src.motion_events==[(3,350,False)] and src.wheel_events==[(3,350)]
    assert m.missed=={'motion':2,'maintenance':0,'wheel':2} and m.overruns==1
    assert not m.optional_enabled and m.arm.due_us==460
    m.wake(460,src);assert src.wheel_events[-1]==(4,460)
    # Late across 8 and 16, do only latest per lane; both missed maintenance
    # and wheel logged, not fabricated back-to-back physical observations.
    m=normal(1);src=Source();m.wake(1870,src)
    assert m.missed=={'motion':15,'maintenance':1,'wheel':1}
    assert src.maintenance_events==[(16,1870)] and src.wheel_events==[(16,1870)]
    res.append(dict(case='overrun explicitly counted; only latest actual opportunity per lane, optional disabled, future absolute grid retained'))
    # 8. Mode turn cancels just uncommitted plan. Old raw event is wake hint,
    # not new epoch's permission; keep same verified nominal cadence.
    m=normal(1);src=Source();first7(m,src);w,p,a=offer8(m,src);old=m.arm
    assert m.mode_change(2,1,850,source_drained=True)
    m.wake(900,src,fresh_opportunity=w,fresh_permit=p,hint=old)
    assert not src.advance_events
    m.wake(920,src);assert src.maintenance_events==[(8,920)] and src.wheel_events==[(8,920)]
    res.append(dict(case='mode transition cancels optional arm, old timer callback cannot establish new sample permission'))
    # 9. Immediate authorized opportunity in actual worker needs no physical
    # timer rearm to a past target. The worker services now once, then arms
    # the next normal lane; exact old timer callback remains only a hint.
    m=normal(1);src=Source();first7(m,src)
    w=Opportunity(1,1,1,805,925,925,0,True)
    p=StartPermit(m.slot,1,805,900,920,True,True)
    d,a=m.offer_plan(w,p,900,source_idle=True,owner_accepting=True)
    assert d is Decision.ADVANCE_PLAN and a.target_us==900 and m.worker_due_now and m.arm is None
    assert m.wake(900,src,fresh_opportunity=w,fresh_permit=p)is Decision.STARTED
    assert not m.worker_due_now and m.arm.due_us==920 and src.advance_events==[(8,900)]
    # Do not let the old nominal arm cause a second action.
    m.wake(900,src);m.wake(920,src)
    assert src.advance_events==[(8,900)] and src.maintenance_events==[(8,920)]
    res.append(dict(case='actual worker event already at eligible optional target; one immediate dispatch, no fake past alarm'))
    return dict(case_count=len(res),cases=res,ordinary_source_same_clock_fixture_only=True,
      actual_device_access=False,physical_latency_observed=False,firmware_generated=False)
if __name__=='__main__':print(json.dumps(verify(),indent=2))

