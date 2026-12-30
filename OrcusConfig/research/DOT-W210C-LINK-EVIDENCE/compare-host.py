from pathlib import Path
import json,hashlib,collections,statistics
p=Path(__file__).resolve().parent
results={}
for link in ('radio','wired'):
 for f in sorted(p.glob('host-'+link+'-*.json'),reverse=True):
  raw=f.read_bytes();a=json.loads(raw.decode('utf-8-sig'))
  if a.get('reason')=='complete' and a['summary']['status']=='observed_host_arrivals':break
 else:raise SystemExit('missing complete '+link+' record')
 q=a['ticks_per_second'];v=a['arrival_ticks']
 assert type(q)==int and q>0 and len(v)==a['summary']['events'] and all(b>a for a,b in zip(v,v[1:]))
 bins=collections.Counter((t-v[0])//q for t in v)
 n=(v[-1]-v[0])//q
 whole=[bins[i] for i in range(n)]
 gaps=[(b-a)*1e6/q for a,b in zip(v,v[1:])]
 results[link]=dict(file=f.name,sha256=hashlib.sha256(raw).hexdigest(),summary=a['summary'],whole_second_counts=whole,median_whole_second=statistics.median(whole),min_whole_second=min(whole),max_whole_second=max(whole),percent_gt_250us=sum(g>250 for g in gaps)/len(gaps)*100)
r=results['radio'];w=results['wired']
out=dict(results=results,wireless_rate_relative_to_wired=r['summary']['host_event_rate_hz']/w['summary']['host_event_rate_hz'],wireless_p99_extra_us=r['summary']['gap_p99_us']-w['summary']['gap_p99_us'],same_control_conditions_user_reported=True,physical_latency_measured=False,usb_bus_rate_measured=False,release_ready=False,reason='wireless host arrival unstable and no measured exposure-to-USB latency; one manual motion window per link')
(p/'wired-radio-comparison.json').write_text(json.dumps(out,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in out.items() if k!='results'},indent=2))

