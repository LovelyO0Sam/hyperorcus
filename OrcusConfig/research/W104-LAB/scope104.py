"""Passive edge export. CLK timestamps include both polarities. No HID."""
from statistics import median
from math import isfinite
from collections import Counter
import csv,json,sys
from latch import classify

def analyze(rows):
 events=[];burst=[];frames=[];edges=[];gate=[];prev=-1
 cs=None
 for row in rows:
  t=float(row['time_us']);k=row['event']
  if not isfinite(t) or t<0 or t<prev:raise ValueError('clock')
  prev=t
  if k=='cs_low':
   if cs is not None:raise ValueError('nested CS')
   cs=t;edges=[]
  elif k=='clk':
   if cs is None or t<=(edges[-1] if edges else cs):raise ValueError('clock outside CS or unresolved')
   edges.append(t)
  elif k=='cs_high':
   tx=bytes.fromhex(row['mosi'])
   if cs is None or not tx or len(edges)!=16*len(tx) or t<=edges[-1]:raise ValueError('incomplete SPI')
   if tx[0]==0x16 and len(tx) in (7,9):
    burst.append((cs,edges[0],edges[-1],t))
    events.append(dict(time_us=t,event='motion_read_end'))
   if tx in (b'\xc0\x41',b'\xc0\x40'):gate.append((edges[0],tx.hex()))
   cs=None
  elif k in ('exposure_end','motion_fall'):
   if k=='exposure_end':frames.append(t)
   events.append(row)
  else:raise ValueError(k)
 if cs is not None or len(burst)<2 or len(frames)<3:raise ValueError('incomplete trace')
 def span(x):return [min(x),median(x),max(x)]
 gaps=[y-x for x,y in zip(frames,frames[1:])]
 period=median(gaps)
 # A gap can also mean capture loss. Require consecutive regular intervals to reacquire.
 interruptions=[];pending=None;stable=0
 for i,dt in enumerate(gaps):
  if not .7*period<dt<1.3*period:
   if pending is None:pending=frames[i]
   stable=0
  elif pending is not None:
   stable+=1
   if stable==3:
    interruptions.append(frames[i+1]-pending);pending=None
 return dict(sensorlock_verified=False,hardware_trigger_proven=False,reads=len(burst),
  setup_us=span([a-c for c,a,b,d in burst]),wire_us=span([b-a for c,a,b,d in burst]),
  hold_us=span([d-b for c,a,b,d in burst]),candidate_bytes_only=gate,
  optical_period_us=period,gap_to_three_regular_intervals_us=interruptions,
  unresolved_gap=pending is not None,motion=classify(events,min(4,period*.1)))

def synth(latched):
 ev=[]
 for i in range(30):
  t=i*50
  ev.append((t,'exposure_end',''))
  if not latched or i%2==0:ev.append((t+1,'motion_fall',''))
  if i%2:
   ev.append((t+16,'cs_low',''))
   ev.extend((t+17+j/16,'clk','') for j in range(112))
   ev.append((t+25,'cs_high','16000000000000'))
 return [dict(time_us=t,event=k,mosi=x) for t,k,x in ev]
if __name__=='__main__':
 if len(sys.argv)>1:
  with open(sys.argv[1],encoding='utf-8-sig',newline='') as f:print(json.dumps(analyze(csv.DictReader(f)),indent=2))
 else:
  for mode in [True,False]:
   a=analyze(synth(mode))
   assert a['motion']['patterns']=={('first_only' if mode else 'one_per_exposure'):13},a
  s=synth(False)
  for key in ['clk','cs_high','cs_low','exposure_end']:
   try:analyze([r for r in s if r['event']!=key])
   except ValueError:pass
   else:raise AssertionError(key)
  def omit(t):return analyze([r for r in s if not(r['event']=='exposure_end' and r['time_us']==t)])
  assert omit(500)['gap_to_three_regular_intervals_us']==[250]
  assert omit(1400)['unresolved_gap']
  print('PASS synthetic only: two MOTION patterns, four incomplete streams, resumed and open gaps')
