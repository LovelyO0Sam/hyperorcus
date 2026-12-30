"""Common-clock optical vs MOTION discrimination during continuous motion.
motion_read_end must denote decoded motion reads, never generic SPI activity.
"""
import math,csv,sys,json
from bisect import bisect_left
from statistics import median
from collections import Counter
def classify(rows,tolerance=4):
 streams={k:[] for k in ('exposure_end','motion_fall','motion_read_end')}
 last=-1
 for row in rows:
  t=float(row['time_us']);k=row['event']
  if t<0 or not math.isfinite(t) or t<last:raise ValueError('nonmonotonic or invalid time')
  if k in streams:streams[k].append(t)
  last=t
 e,m,r=streams.values()
 if len(e)<3 or len(r)<2 or any(b<=a for s in (e,r) for a,b in zip(s,s[1:])):raise ValueError('Independent exposure and read edges required')
 period=median(b-a for a,b in zip(e,e[1:]))
 if not 0<tolerance<period/2:raise ValueError('Ambiguous tolerance')
 tally=Counter();skipped=0
 for a,b in zip(r,r[1:]):
  if a<=e[0] or b>=e[-1]:continue
  i=bisect_left(e,a);j=bisect_left(e,b)
  if j-i<2:continue
  if any(not .7*period<x-y<1.3*period for x,y in zip(e[i:j+1],e[i-1:j])) or min(a-e[i-1],e[i]-a,b-e[j-1],e[j]-b)<=tolerance:
   skipped+=1;continue
  edges=m[bisect_left(m,a):bisect_left(m,b)]
  if len(edges)==j-i and all(abs(x-y)<=tolerance for x,y in zip(e[i:j],edges)):key='one_per_exposure'
  elif len(edges)==1 and abs(edges[0]-e[i])<=tolerance:key='first_only'
  else:key='other'
  tally[key]+=1
 return dict(multi_exposure_windows=sum(tally.values()),excluded=skipped,patterns=dict(tally),
  inconclusive=not tally or len(tally)!=1 or bool(tally['other']),sensorlock_verified=False)
def synth(step,latch):
 events=[];held=False
 for i in range(10003):
  t=i*125
  events.append((t,'exposure_end'))
  if not held or not latch:events.append((t+2,'motion_fall'))
  held=True
  if i%step==0:events.append((t+70,'motion_read_end'));held=False
 return [dict(time_us=t,event=k) for t,k in events]
if __name__=='__main__':
 if len(sys.argv)==2:
  with open(sys.argv[1],encoding='utf-8-sig',newline='') as f:print(json.dumps(classify(csv.DictReader(f)),indent=2))
 else:
  runs=[]
  for step in (1,2,3,4):
   for latch in (False,True):
    rows=synth(step,latch);out=classify(rows)
    assert out['inconclusive']==(step==1)
    if step>1:assert out['patterns']=={('first_only' if latch else 'one_per_exposure'):10001//step}
    runs.append(dict(step=step,latch=latch,**out))
  assert classify([row for row in synth(2,False) if row['event']!='motion_fall'])['inconclusive']
  with open('latch.json','w') as f:json.dump(dict(synthetic=True,runs=runs),f,indent=2)
  print('PASS',len(runs),'read-clear challenges + missing MOTION')
