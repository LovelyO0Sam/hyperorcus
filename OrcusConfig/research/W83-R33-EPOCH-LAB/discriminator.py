"""Passive discriminator for common-clock traces. No automatic lock inference."""
from optical import analyze,summary
from statistics import median
from bisect import bisect_left
import csv,json,sys,math
def evaluate(rows):
 rows=list(rows);result=analyze(rows)
 def times(key):return [float(r['time_us']) for r in rows if r['event']==key]
 e,m,s,sof=map(times,('exposure_end','motion_fall','spi_start','sof'))
 # Independently count exposed frames per polling interval. A high circular
 # concentration alone is insufficient with missing or extra optical frames.
 def per(intervals,events):
  counts={}
  for a,b in zip(intervals,intervals[1:]):
   if not 120<=b-a<=130:continue
   n=bisect_left(events,b)-bisect_left(events,a)
   counts[n]=counts.get(n,0)+1
  return counts
 def distances(ts):
  for t in m:
   i=bisect_left(ts,t)
   if 0<i<len(ts):yield min(t-ts[i-1],ts[i]-t)
 result.update(exposures_per_sof=per(sof,e),motion_per_sof=per(sof,m),
   nearest_spi_distance_us=summary(list(distances(s))),nearest_optical_distance_us=summary(list(distances(e))))
 return result
def response(rows):
 # A single recorded configuration transition. Reject mixed windows and gaps.
 rows=list(rows)
 stamps=[float(r['time_us']) for r in rows]
 if any(not math.isfinite(t) or t<0 for t in stamps) or any(b<a for a,b in zip(stamps,stamps[1:])):raise ValueError('Invalid trace clock')
 edges=[float(r['time_us']) for r in rows if r['event']=='exposure_end']
 marks=[float(r['time_us']) for r in rows if r['event']=='commit']
 if len(marks)!=1:raise ValueError('One independent commit marker required')
 i=bisect_left(edges,marks[0])
 if i<33 or len(edges)-i<33:raise ValueError('Insufficient optical samples')
 intervals=[b-a for a,b in zip(edges,edges[1:])]
 before,after=intervals[i-33:i-1],intervals[i:i+32]
 pre,post=median(before),median(after)
 if any(not .5*pre<t<1.5*pre for t in before+after+[intervals[i-1]]):raise ValueError('Gap or ambiguous transition')
 return dict(pre_us=summary(before),post_us=summary(after),period_change_us=post-pre,
   crossing_residual_us=intervals[i-1]-pre,actuator_verified=False)
if __name__=='__main__':
 with open(sys.argv[1],encoding='utf-8-sig',newline='') as f:
  rows=list(csv.DictReader(f))
 if any(r['event']=='commit' for r in rows):
  print(json.dumps(response(rows),indent=2))
 else:print(json.dumps(evaluate(rows),indent=2))
