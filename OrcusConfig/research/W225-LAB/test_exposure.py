"""Synthetic edge sequences only. No optical measurements."""
from exposure_audit import audit

def trace(tags,period=125):
    def event(t,k,tag=''):
        return dict(time_us=t,event=k,frame_id=tag)
    yield event(0,'usb')
    for i,tag in enumerate(tags):
        t=i*period
        yield event(t+20,'pulse')
        yield event(t+32,'optical',tag)
        yield event(t+85,'read',tag)
        yield event(t+94,'end')
        yield event(t+period,'usb',tag)

r=audit(trace(['']*2000))
assert r['identity_unknown']==2000 and not r['matched_independent_ids'] and not r['errors']
assert r['us']['optical_to_usb']['median']==93
assert audit(trace(['a']),min_processing_us=54)['errors']=={'processing_budget':1}
assert audit(trace(['a']),min_processing_us=53)['matched_independent_ids']==1
assert audit(trace(['a','b']))['matched_independent_ids']==2
assert audit(trace(['a','a']))['errors']=={'reused_frame':1}
for i,k in enumerate(('pulse','optical','read','end'),1):
    rows=list(trace(['a']))
    assert audit(rows[:i]+rows[i+1:])['errors']=={'missing_'+k:1}
    assert audit(rows[:i+1]+rows[i:])['errors']=={'multiple_'+k:1}
rows=list(trace(['a']))
rows[-1]['frame_id']='b'
assert audit(rows)['errors']=={'identity_mismatch':1}
rows[2]['time_us']=85
assert 'order_or_insufficient_resolution' in audit(rows)['errors']
assert audit(trace(['a'],250))['errors']=={'usb_cadence':1}
assert not audit(trace(['a'],250),4000)['errors']
for bad in (float('nan'),float('inf'),-1):
    rows[1]['time_us']=bad
    try: audit(rows)
    except ValueError: pass
    else: raise AssertionError
print('PASS synthetic optical timing, unknown identity, missing/extra, stale, cadence and order')
