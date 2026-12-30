"""Analyze simultaneous external edges. Never imputes exposure from SPI or SOF."""
import argparse,bisect,csv,json,math,statistics
from collections import Counter

def summary(xs):
 if not xs:return None
 xs=sorted(xs)
 return dict(n=len(xs),min=xs[0],median=statistics.median(xs),p99=xs[math.ceil(.99*len(xs))-1],max=xs[-1])

def analyze(rows):
 streams={name:[] for name in ('exposure_end','motion_fall','spi_start','spi_end','sof','rf_slot')}
 last=-1
 for row in rows:
  t=float(row['time_us']);k=row['event']
  if k not in streams or not math.isfinite(t) or t<0 or t<last:raise ValueError(row)
  streams[k].append(t);last=t
 e=streams['exposure_end']
 if len(e)<3 or any(a>=b for a,b in zip(e,e[1:])):raise ValueError('Need independent optical exposure ends in increasing order')
 period=statistics.median(b-a for a,b in zip(e,e[1:]))
 counts=Counter();delays={k:[] for k in streams if k!='exposure_end'}
 gaps=0
 for a,b,c in zip(e,e[1:],e[2:]):
  if not all(.5*period<x<1.5*period for x in (b-a,c-b)):
   gaps+=1;continue
  # Half-open nearest-exposure cells. Never borrow an edge across an optical gap.
  for k,v in delays.items():
   ts=streams[k];i=bisect.bisect_left(ts,(a+b)/2);j=bisect.bisect_left(ts,(b+c)/2)
   if k=='motion_fall':counts[j-i]+=1
   if j-i==1:v.append(ts[i]-b)
 phase={}
 for k in ('exposure_end','rf_slot','spi_start','spi_end'):
  values=[];sof=streams['sof']
  for t in streams[k]:
   i=bisect.bisect_right(sof,t)
   if 0<i<len(sof) and 62.5<sof[i]-sof[i-1]<187.5:
    values.append((t-sof[i-1])/(sof[i]-sof[i-1])*2*math.pi)
  if values:
   x=sum(map(math.cos,values));y=sum(map(math.sin,values))
   phase[k]=dict(n=len(values),concentration=math.hypot(x,y)/len(values),mean_cycle=(math.atan2(y,x)/(2*math.pi))%1)
 return dict(events={k:len(v) for k,v in streams.items()},optical_period_us=period,
  excluded_gap_cells=gaps,motion_edges_per_cell=dict(counts),
  motion_one_per_cell_10k=counts[1]>=10000 and counts[1]==len(e)-2,
  unique_offset_us={k:summary(v) for k,v in delays.items()},phase_vs_8k_sof=phase,
  actuator_verified=False,sensorlock_verified=False)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('csv')
 with open(p.parse_args().csv,encoding='utf-8-sig',newline='') as f:print(json.dumps(analyze(csv.DictReader(f)),indent=2))
