from pathlib import Path
from collections import Counter
import json
lab=Path(__file__).resolve().parent
out={}
for p in (lab/'evidence').glob('host-wired-*.json'):
    x=json.loads(p.read_text(encoding='utf-8-sig'))
    t=x['arrival_ticks']
    hz=x['ticks_per_second']
    if not t or x['reason']!='complete':continue
    bins=Counter(v*10//hz for v in t)
    rates=sorted(bins[i]*10 for i in range(150))
    out[p.name]=dict(summary=x['summary'],p10_hz=rates[15],median_hz=rates[75],p90_hz=rates[135],peak_hz=rates[-1],bins_above_7800=sum(v>=7800 for v in rates))
print(out)
(lab/'arrival235.json').write_text(json.dumps(out,indent=2))
