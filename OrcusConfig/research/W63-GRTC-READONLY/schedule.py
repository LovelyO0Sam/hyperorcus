"""Counterexamples and conditional model only. Never schedules real events."""
from pathlib import Path
import sys,json,itertools
from bisect import bisect_right
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'W63-CAPTURE-FOLLOWUP'))
from collector import Collector,MOD
def gap(points):
 return max(b-a for a,b in zip(points,points[1:]+(132,)))
def check():
 # Track/Probe sample points in a nominal 8 kHz model. Never infer pulse duration.
 times=[125000*i+t*1000 for i in range(100) for t in (56,74,84,91,106)]
 def levels(period,phase,width):
  return tuple(int((t-phase)%period>=width) for t in times)
 a=levels(125000,5000,3000)
 assert a==levels(62500,5000,3000)==levels(125000,15000,3000)==(1,)*500
 # Same non-flat observations from a 1:1 and 2:1 pulse train.
 b=levels(125000,81000,5000)
 assert b==levels(62500,81000,5000) and b[:5]==(1,1,0,1,1)
 # Ignore 46/50/56/91/96 SPI-critical opportunities. 74 and 106
 # are logical points after existing decisions, with unknown actual WCET.
 base=(0,74,106)
 optimum=min((gap((0,x,74,106)),x) for x in range(1,46))
 assert optimum==(37,37)
 proposed=(0,37,74,106)
 bounds={}
 for name,points in [('prior',(0,46,84,106)),('exclude_SPI',base),('one_new_point',proposed)]:
  g=gap(points)
  bounds[name]=dict(points_us=points,max_gap_us=g,span_with_uncertainty_us=g+5,
                    margin_at_50_us=50-g-5,margin_at_62_5_us=62.5-g-5)
 # Conservative illustrative envelope +/-1.5 us dispatch and +/-1 us quantization.
 total=count=0
 for period in (42500,45000,50000,62500,93750,125000):
  for phase in range(0,period,500):
   for slot in (117,125,132):
    edges=list(range(phase-2*period,slot*6000+1501,period))
    for sign in (-1,1):
     seq=Collector(period,True);out=[]
     for i,t in enumerate([1000*(j*slot+p) for j in range(6) for p in proposed]+[6000*slot]):
      actual=t+sign*(-1)**i*1500
      edge=edges[bisect_right(edges,actual)-1]
      origin=MOD-250000
      stamp=(origin+(edge//1000)*1000)%MOD
      r=seq.read((origin+t-2500)%MOD,(origin+t+2500)%MOD,stamp)
      if not i:assert r=='seed';first=actual
      elif r=='edge':out.append(stamp)
      else:assert r=='empty'
     assert out==[(origin+x//1000*1000)%MOD for x in edges if first<x<=actual]
     total+=1;count+=len(out)
 for dt,min_ns in [(46000,50000),(37000,42000),(74000,62500)]:
  c=Collector(min_ns,True)
  assert c.read(MOD-2500,2500,MOD-9000)=='seed'
  assert c.read(dt-2500,dt+2500,dt-1000)=='abort'
  assert not c.enabled
 # At constant period a fixed offset cannot hold for every report
 # unless report period is an integer multiple of exposure period.
 from math import gcd
 phases={p:p//gcd(p,125000) for p in (50000,62500,93750,125000)}
 return dict(model_only=True,real_capture=False,installed_changes=False,periods_ns_to_phase_count=phases,
  same_levels_different_edge_counts_per_100_reports=[100,200],nonflat_bits=list(b[:5]),
  assumed_halfwidth_ns=2500,alternatives=bounds,synthetic_sequences=total,recovered=count,rejected_bounds=3)
if __name__=='__main__':
 if not __debug__:raise RuntimeError('assertions required')
 d=check();print(d);(HERE/'schedule.json').write_text(json.dumps(d,indent=2))
