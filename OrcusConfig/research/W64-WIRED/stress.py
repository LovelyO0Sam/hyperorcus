from analysis64 import *
from bisect import bisect_right
def alias():
 samples=[]
 for p in sorted(base.glob('20261227-03*.csv')):
  for row in csv.DictReader(p.open()):
   l,h,e=struct.unpack_from('<III',bytes.fromhex(row['report_hex']),17)
   assert h==1<<20 and e>=l
   samples.append((l*1000,(e+1)*1000))
 # Entire bracket high including sub-tick extension, for a 1us low pulse.
 def high(period,phase):
  return all((a-phase)%period>=1000 and (a-phase)%period+b-a<period for a,b in samples)
 good={p:[k for k in range(0,p,250) if high(p,k)] for p in (125000,62500,50000,46250,93750)}
 return {p:[len(v),v[:3]] for p,v in good.items()}
def segmented():
 out={}
 for x in (33,34,35,36,37):
  pts=(0,x,74,106)
  bound=1000*max(x,74-x,32,132-106)+5000
  sims=edges=0
  for period in (46250,50000,62500,93750,125000):
   for a,b in itertools.product((117,118,125,132),repeat=2):
    times=[1000*(i+t) for i in (0,a,a+b) for t in pts]
    for phase in range(0,period,1000):
     for sign in (-1,1):
      col=Collector(period,True);prev=None
      for i,t in enumerate(times):
       instant=t+sign*(-1)**i*1500
       index=(instant-phase)//period
       latch=phase+index*period
       shift=MOD-125000
       state=col.read((shift+t-2500)%MOD,(shift+t+2500)%MOD,(shift+latch//1000*1000)%MOD)
       expected='seed' if prev is None else 'empty' if prev==index else 'edge'
       assert state==expected and (prev is None or index-prev<=1)
       prev=index;edges+=int(state=='edge')
      sims+=1
  out[x]=dict(span_ns=bound,margin_at_46250_ns=46250-bound,before_46_after_1_5_late_and_8_cost_ns=1000*(46-x)-9500,sequences=sims,edges=edges)
 # A 2us positive delay on second latch shrinks 46.25 to 44.25 for next gap.
 # Fixed +/-2.5 us sample uncertainty is separate from differential propagation uncertainty.
 for p in (42000,44000,46250,50000):
  for x,d in out.items():
   c=Collector(p,True);a=x*1000
   assert c.read(a-2500,a+2500,a-3000)=='seed'
   assert (c.read(71500,76500,73000)=='edge')==(d['span_ns']<p)
 return out
if __name__=='__main__':
 if not __debug__:raise RuntimeError()
 z=dict(model_only=True,bracket_compatible_1us_pulses=alias(),segmented=segmented())
 print(z);(base/'bounds.json').write_text(json.dumps(z,indent=2))
