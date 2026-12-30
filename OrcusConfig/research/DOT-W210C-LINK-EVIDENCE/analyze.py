import json,hashlib,math,statistics
from pathlib import Path
root=Path(r'D:\code\ViperV4Pro-OpenConfig\OrcusConfig')
lab=root/'research/W210C-LAB'
out=root/'research/DOT-W210C-LINK-EVIDENCE'
results=[]
for p in sorted(lab.glob('radio-*.json')):
 data=p.read_bytes()
 x=json.loads(data);r=x['rows']
 if len(r)<2:continue
 dt=r[-1]['t']-r[0]['t'];pairs=list(zip(r,r[1:]))
 if dt<=0 or any(b['t']<=a['t'] or b['frames']<a['frames'] for a,b in pairs):continue
 # Distinct page-7 snapshots can undercount an 8-bit saturated/modulo counter.
 stage=[sum(((b['wraps']>>i)-(a['wraps']>>i))%256 for a,b in pairs) for i in (0,8,16,24)]
 results.append(dict(file=p.name,sha256=hashlib.sha256(data).hexdigest(),page7_samples=len(r),duration_s=dt,logical_frame_rate_hz=(r[-1]['frames']-r[0]['frames'])/dt,stage_wrap_lower_bound=stage,conflict_observed_values=sorted(set(a['conflicts'] for a in r)),page4_service_minus_raw_ticks_min_median_max=x['summary']['delay'],phase_in_30_34us_samples=sum(30<=a['phase']<=34 for a in r),page4_wrap_delta=r[-1]['wrap_total']-r[0]['wrap_total'],page4_not_same_time=True))
assert len(results)==7
all_count=[sum(r['stage_wrap_lower_bound'][k] for r in results) for k in range(4)]
o=dict(results=results,stage_wrap_lower_bound_total=all_count,phase_count_fields_not_exact=True,logical_frame_rate_range_hz=[min(r['logical_frame_rate_hz'] for r in results),max(r['logical_frame_rate_hz'] for r in results)],host_usb_event_rate_measured=False,physical_exposure_to_usb_measured=False,final_firmware_ready=False)
(out/'link-evidence.json').write_text(json.dumps(o,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in o.items() if k!='results'},indent=2))

