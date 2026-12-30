"""Offline timing audit for a single common-clock instrument capture.

Input CSV: time_ns,event. Events: exposure (independent optical reference),
fall (P0.08 falling), read (SPI read start), optional usb or rf marker.
No inferred frame identities or cross-clock subtraction.
"""
import argparse,csv,json
from bisect import bisect_left
from math import ceil
from pathlib import Path

def summary(samples):
 if not samples:return None
 a=sorted(samples)
 return dict(n=len(a),min_ns=a[0],median_ns=a[(len(a)-1)//2],
             p99_ns=a[ceil(len(a)*.99)-1],max_ns=a[-1])

def audit(events,offset=0):
 signals={name:[] for name in ('exposure','fall','read','usb','rf')}
 previous=-1
 for t,name in events:
  if name not in signals or type(t)!=int or t<0 or t<previous:
   raise ValueError('invalid event or unsorted timestamp')
  series=signals[name]
  if series and series[-1]==t:raise ValueError('duplicate marker')
  series.append(t)
  previous=t
 optical=signals['exposure'];reads=signals['read'];falls=signals['fall']
 if len(optical)<3 or len(reads)<2:raise ValueError('insufficient reference intervals')
 if signals['usb'] and signals['rf']:raise ValueError('use one transport per capture')
 # Only score interior frames with both calibrated midpoint boundaries
 # inside the read span. Missing edges must never shift later pairings.
 def bins(boundaries):
  hist=[0,0,0];delays=[];skipped=0
  for l,r,origin in boundaries:
   if l<reads[0] or r>reads[-1]:
    skipped+=1;continue
   a=bisect_left(falls,l);b=bisect_left(falls,r)
   hist[min(2,b-a)]+=1
   if b-a==1:delays.append(falls[a]-origin)
  return dict(empty=hist[0],single=hist[1],multiple=hist[2],outside_span=skipped,
              single_offset=summary(delays))
 mid=[(x+y+1)//2+offset for x,y in zip(optical,optical[1:])]
 frames=bins(zip(mid,mid[1:],optical[1:-1]))
 windows=bins(zip(reads,reads[1:],reads))
 return dict(hardware_authorized=False,lock_claim=False,
             input_counts={k:len(v) for k,v in signals.items()},
             calibration_ns=offset,exposure_period=summary([b-a for a,b in zip(optical,optical[1:])]),
             optical_frames=frames,read_windows=windows,
             million_single_frames=frames['single']>=1000000 and not frames['empty'] and not frames['multiple'],
             marker_periods={k:summary([b-a for a,b in zip(v,v[1:])]) for k,v in signals.items() if k in ('usb','rf','read')})

def selftest():
 for period in (50000,62500,93750,125000):
  base=[(i*125000,'read') for i in range(101)]
  optics=[(t,'exposure') for t in range(0,12500000,period)]
  edges=[(t+4500,'fall') for t,_ in optics]
  r=audit(sorted(base+optics+edges))
  assert r['optical_frames']['single']==len(optics)-2
  assert r['optical_frames']['single_offset']['p99_ns']==4500
  if period<=62500:assert r['read_windows']['multiple']==100
  # Preserve total number of edges but duplicate one frame and miss another.
  edges[5]=(edges[6][0]+500,'fall')
  r=audit(sorted(base+optics+edges))
  assert r['optical_frames']['empty']==r['optical_frames']['multiple']==1
  assert not r['million_single_frames']
  assert audit(sorted(base+optics))['optical_frames']['empty']==len(optics)-2
 for bad in ([(1,'read'),(0,'read')],[(1,'read')]*2,[(1,'unknown')]):
  try:audit(bad)
  except ValueError:continue
  raise AssertionError('bad input accepted')
 return dict(synthetic_only=True,periods=4,scenarios=12,invalid_inputs=3)

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('csv',nargs='?',type=Path)
 parser.add_argument('--offset-ns',type=int,default=0)
 args=parser.parse_args()
 if args.csv:
  with args.csv.open(encoding='utf-8-sig',newline='') as f:
   result=audit(((int(row['time_ns']),row['event']) for row in csv.DictReader(f)),args.offset_ns)
 else:
  if not __debug__:raise RuntimeError('assertions required')
  result=selftest()
 print(json.dumps(result,indent=2))
