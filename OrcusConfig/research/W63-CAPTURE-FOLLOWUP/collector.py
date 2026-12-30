"""Last-capture reconstruction under a separately established spacing bound.
No register access. All clocks in this test are synthetic, in nanoseconds.
"""
import itertools,json
from pathlib import Path
from bisect import bisect_right
MOD=(1<<52)*1000

class Collector:
 def __init__(self,minimum_ns=None,proof=False):
  self.minimum=minimum_ns
  self.enabled=bool(proof and type(minimum_ns)==int and 0<minimum_ns<MOD//2)
  self.last=None
 def read(self,lo,hi,stamp,*,coherent=True,same_epoch=True):
  if not self.enabled:return 'off'
  if not coherent or not same_epoch or not all(type(x)==int and 0<=x<MOD for x in (lo,hi,stamp)):
   self.enabled=False
   return 'abort'
  if (hi-lo)%MOD>=self.minimum:
   self.enabled=False
   return 'abort'
  if self.last is None:
   self.last=(lo,hi,stamp)
   return 'seed'
  start,end,old=self.last
  span=(hi-start)%MOD
  # Both the previous and current sampling instants may lie anywhere
  # inside their brackets. Never bridge an uncertain interval.
  if not (0< span <self.minimum and (end-start)%MOD <= (lo-start)%MOD <= span):
   self.enabled=False
   return 'abort'
  self.last=(lo,hi,stamp)
  if stamp==old:return 'empty'
  if (stamp-start)%MOD>span or not 0<(stamp-old)%MOD<MOD//2:
   self.enabled=False
   return 'abort'
  return 'edge'

def check():
 assert Collector().read(0,1,0)=='off'
 # Use scheduled opportunities only. This does not assert available CPU time.
 slots=(0,46,50,56,74,84,91,96,106)
 def score(s):
  return max(b-a for a,b in zip(s,s[1:]+(s[0]+125,)))
 optimum={}
 for k in range(1,5):
  best=min(itertools.combinations(slots,k),key=score)
  optimum[k]=dict(points_us=best,max_gap_us=score(best))
 assert optimum[3]['max_gap_us']==46
 points=(0,46,84)
 assert score(points)==46
 robust=(0,46,84,106)
 assert max(max(b-a for a,b in zip(robust,robust[1:]+(slot,))) for slot in range(117,133))==46
 cases=events=0
 for period in (50000,62500,93750,125000):
  for phase in range(0,period,250):
   for slot,points_used in ((125,points),(117,robust),(132,robust)):
    end=slot*10000
    edges=list(range(phase-2*period,end+1001,period))
    for skew in (-1,1):
     stream=Collector(period,True)
     records=[]
     for index,t in enumerate([slot*1000*j+1000*p for j in range(10) for p in points_used]+[end]):
      instant=t+skew*(-1)**index*1000
      edge=edges[bisect_right(edges,instant)-1]
      base=MOD-500000
      # Floor the edge to a 1 us timestamp. Synthetic sample instants
      # are on the same grid, with independent conservative brackets.
      stamp=(base+edge//1000*1000)%MOD
      res=stream.read((base+t-1500)%MOD,(base+t+1500)%MOD,stamp)
      if index==0:assert res=='seed';first=instant
      elif res=='edge':records.append(stamp)
      else:assert res=='empty'
     assert records==[(base+x//1000*1000)%MOD for x in edges if first<x<=instant]
     cases+=1;events+=len(records)
 for args in [(50000,50000,1000),(50,10,0),(5000,5100,5200),(5000,5100,MOD-1)]:
  c=Collector(50000,True);c.read(0,1,0)
  assert c.read(*args)=='abort' and c.read(5101,5200,5101)=='off'
 for flags in [dict(coherent=False),dict(same_epoch=False)]:
  assert Collector(50000,True).read(0,1,0,**flags)=='abort'
 # Two different event histories give the exact same sparse samples.
 def observed(seq):return [max(x for x in seq if x<=t) for t in (0,125000)]
 assert observed([0,100000])==observed([0,50000,100000])
 return dict(synthetic=True,hardware_enabled=False,ideal_opportunities=optimum,
             nominal_us=points,trim_extremes_us=robust,bracket_halfwidth_ns=1500,synthetic_sequences=cases,
             recovered_events=events,fault_cases=6,verified_minimum_ns=None)
if __name__=='__main__':
 if not __debug__:raise RuntimeError('assertions required')
 d=check();print(d);Path(__file__).with_suffix('.json').write_text(json.dumps(d,indent=2))

