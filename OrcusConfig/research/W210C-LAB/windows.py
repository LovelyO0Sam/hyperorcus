import json,glob,statistics
from pathlib import Path
result=[]
for f in sorted(glob.glob('radio-*.json')):
 x=json.load(open(f));s=x['summary'];r=x['rows']
 if len(r)<2:continue
 diff=lambda a,b,k:(b[k]-a[k])%2**32
 pairs=list(zip(r,r[1:]))
 stages=[sum(((b['wraps']>>i)-(a['wraps']>>i))%256 for a,b in pairs) for i in (0,8,16,24)]
 n=diff(r[0],r[-1],'frames');w=s['wraps']
 result.append(dict(file=f,hz=round(s['hz'],1),frames=n,wraps=w,stages_low=stages,accounted=round((n+w)/s['seconds'],1),corrections=s['short']+s['long'],ref_changes=sum(a['ref']!=b['ref'] for a,b in pairs),samples=len(r),valid=s['valid'],delay=s['delay'],service_rejects=s['rejects']['service'],in_band=sum(30<=a['phase']<=34 for a in r),failures=s['failures']))
 print(*result[-1].values())
Path('windows.json').write_text(json.dumps(result,indent=2))
