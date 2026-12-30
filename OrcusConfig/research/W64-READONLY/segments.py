"""Synthetic only. Inclusive uncertainties, strict lower bound on edge spacing."""
from pathlib import Path
import sys,itertools,json
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'W63-GRTC-READONLY'))
import schedule as base
from schedule import Collector,MOD
def run():
 data=base.check()
 points=(0,37,74,106)
 def trial(ts,minimum):
  c=Collector(minimum,True)
  for t in ts:
   v=MOD-125000+t*1000
   if c.read((v-2500)%MOD,(v+2500)%MOD,(v//50000*50000)%MOD)=='abort':return False
  return True
 missed={str(p):[] for p in points}
 spans=set();count=0
 for a,b in itertools.product(range(117,133),repeat=2):
  ts=[v+p for v in (0,a,a+b) for p in points]
  assert not trial(ts,42000) and trial(ts,42001)
  for j in range(4):
   if trial(ts[:4+j]+ts[5+j:],50000):missed[str(points[j])].append([a,b])
  for u,v in zip(ts,ts[1:]):
   for first,last in itertools.product((-2500,2500),repeat=2):
    spans.add((v-u)*1000+last-first);count+=1
 assert max(spans)==42000 and min(spans)==6000
 assert missed['106']==[[a,b] for a in range(117,133) for b in (117,118)]
 assert all(not missed[str(p)] for p in (0,37,74))
 # Identical last register if two latches occur in one blind interval.
 def last(edges):return [max(t for t in edges if t<=r) for r in (0,74000,106000)]
 assert last([-49000,1000,51000,101000])==last([-49000,51000,101000])
 # Stricter engineering rule: flag any skipped slot even when recovery could be unique.
 return dict(baseline=data,model_only=True,period_pairs=256,endpoint_cases=count,
   extrema_ns=[min(spans),max(spans)],rejected_ns=42000,conditional_pass_ns=42001,
   missing_one_conditional_pass_at_50us=missed,alias_example_ns=last([-49000,51000,101000]),
   nominal_distances_to_next_guard_us=[46,9,10,11],
   remaining_if_late_1_5_and_cost_8_us=[36.5,-.5,.5,1.5])
if __name__=='__main__':
 if not __debug__:raise RuntimeError()
 r=run();(here/'segments.json').write_text(json.dumps(r,indent=2));print(r['endpoint_cases'],r['baseline']['synthetic_sequences'])
