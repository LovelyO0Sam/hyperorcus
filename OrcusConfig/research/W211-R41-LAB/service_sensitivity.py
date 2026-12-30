from pathlib import Path
import hashlib,json
root=Path(r'D:\code\ViperV4Pro-OpenConfig\OrcusConfig')
p=root/'research/DOT-W210C-EARLY-PUBLISH-FAST0-LAB'
rows=[];files=[]
for f in sorted((root/'research/W210C-LAB').glob('radio-*.json')):
 raw=f.read_bytes()
 r=json.loads(raw)['rows']; rows.extend(r)
 files.append(dict(file=f.name,sha256=hashlib.sha256(raw).hexdigest(),samples=len(r)))
admissible=lambda r,added:32<=r['raw']<=255 and 0<=r['delay']+added<=96
out=dict(total=len(rows),files=files,service_age_guard_ticks=96,sensitivity=[dict(hypothetical_added_ticks=x,age_guard_pass_samples=sum(admissible(r,x) for r in rows)) for x in (0,4,8,16,32,64)],model_only=True,notes="Observed old page4 samples; hypothetical added service delay is not measured or predicted new firmware. Other guard checks are not included. No physical latency claim.")
(p/'service-age-sensitivity.json').write_text(json.dumps(out,indent=2))
print(out['sensitivity'])

