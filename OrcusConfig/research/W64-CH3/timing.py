"""Read-only inference from historical samples, synthetic timing and stock SPI trace replay."""
from inspect_stock import *
import csv,itertools
sys.path.insert(0,str(LAB.parent/'W63-CAPTURE-FOLLOWUP'))
from collector import Collector,MOD
def pulse_limits():
 # modulo 0.25 us grids; use full bracket extension by 1 tick, or point anywhere in bracket.
 intervals=[]
 for f in sorted(LAB.parent.glob('W64-WIRED/2026*.csv')):
  for r in csv.DictReader(f.open()):
   a,h,z=struct.unpack_from('<III',bytes.fromhex(r['report_hex']),17)
   assert h==1<<20 and z>=a
   intervals.append((a*4,(z+1)*4))
 assert len(intervals)==38
 out={}
 for period in (125,93.75,62.5,50,46.25):
  p=int(period*4)
  def limits(phase):
   # Full interval high: earliest possible next bracket start.
   # Some point high: earliest end among brackets starting at or after phase,
   # with straddling brackets also constrained by previous cycle.
   rel=[((a-phase)%p,b-a) for a,b in intervals]
   return min((t if t+d<=p else 0) for t,d in rel),min(t+d for t,d in rel)
  scores=[limits(i) for i in range(p)]
  out[period]=[max(s[k] for s in scores)/4 for k in (0,1)]
 return out
def prefix():
 matched=[]
 for rd in (0,165,255):
  def seq(i,j):return [(e['page'],e['reg'],e['value']) for e in S.run(im,S.DISPATCH,rd_value=rd,args=(i,j)) if e['op']=='write']
  for j in (2,3):
   a,d=seq(3,j),seq(4,j)
   diff=[k for k,(x,y) in enumerate(zip(a,d)) if x!=y]
   assert len(a)==len(d)==135 and diff==([32,76,92,97,131] if j==2 else [32,64,76,97,131])
   assert a[1]==(7,64,65) and a[32]==(7,66,40) and d[32]==(7,66,37) and a[133]==(7,64,64)
   assert a[33:diff[1]]==d[33:diff[1]]
   matched.append([rd,j,diff])
 return matched
def compare(x):
 # Allow a one-sided delay after 74/106. GRTC quantization and ordinary dispatch already in 2.5.
 def span(slot,late):
  ts=[0,x,74,106,slot]
  return [b-a+5+(late if b in (74,106) else 0) for a,b in itertools.pairwise(ts)]
 cases=0;table={}
 for extra,prop in itertools.product((0,1,2,3,4),(0,1,2,3,4)):
  # propagation variability maximum minus minimum (not absolute latency)
  worst=max(max(span(s,extra)) for s in range(117,133))
  threshold=worst+prop
  table[f'{extra},{prop}']=threshold
  for p,slot in itertools.product((42,44,46.25,50,62.5,93.75,125),range(117,133)):
   c=Collector(int((p-prop)*1000),True)
   for i,t in enumerate((0,x,74,106,slot)):
    t*=1000
    r=c.read((MOD-100000+t-2500)%MOD,(MOD-100000+t+2500+(extra*1000 if i in (2,3) else 0))%MOD,MOD-120000)
    if r=='abort':break
    assert r==('empty' if i else 'seed')
   assert c.enabled==(p>threshold)
   cases+=1
 misses={}
 for omit in (0,x,74,106):
  ok=[]
  for slot in range(117,133):
   ts=[106-slot,0,x,74,106,slot]
   ts.remove(omit)
   if max(b-a+5 for a,b in itertools.pairwise(ts))<50:ok.append(slot)
  misses[omit]=ok
 # Inject faults separately. Stale CC from a disabled path can look identical to static input.
 for why in ('epoch','tear','long','backwards'):
  c=Collector(50000,True);assert c.read(0,5000,MOD-5000)=='seed'
  t=x*1000
  assert c.read(t,50000 if why=='long' else t+5000,MOD-6000 if why=='backwards' else t-1000,coherent=why!='tear',same_epoch=why!='epoch')=='abort'
  assert c.read(75000,80000,74000)=='off'
 def trace(edges):
  c=Collector(50000,True);r=[]
  for t in (10000,10000+x*1000,84000,116000):
   r.append(c.read(t-2500,t+2500,max(e for e in edges if e<=t)))
  return r
 # Only edge 25 us latched in both. The second physical edge at 75 us can be invisible.
 assert trace([0,25000])==['seed','edge','empty','empty']
 assert trace([0,25000,75000])==['seed','edge','edge','empty']
 return dict(cases=cases,strict_min_period_us=table,single_missing_50=misses,stop_faults=4,
             max_cost_before46_if_late1_5=46-x-1.5)
if __name__=='__main__':
 if not __debug__:raise RuntimeError()
 data=dict(model_only=True,pulse_limits=pulse_limits(),matched=prefix(),points={x:compare(x) for x in (35,37)})
 print(data['pulse_limits'],[a['single_missing_50'] for a in data['points'].values()])
 Path('bounds.json').write_text(json.dumps(data,indent=2))

