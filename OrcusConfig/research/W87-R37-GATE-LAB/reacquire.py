"""Compare two actual radio firmware pairs with emulated timer inputs."""
import dual as d
from dual import w,r
import sys,json
sys.path.append(str(w.LAB.parent/'W86-R36-STREAM-LAB'))
import firmware86,receiver36
def run(rx,fw,im,b,old):
 counts=[]
 for bad_first in (False,True):
  with d.setup(rx) as dev:
   magic=receiver36.MAGIC if old else r.MAGIC
   assert d.request(dev,1,magic=magic)[0]==160
   d.sof(dev,1000,1);d.sof(dev,1125,2)
   for i in range(4):
    a=d.ack(dev,1145+i,57 if bad_first and i==0 else 16)
    if not old:assert a[0]==2
   counts.append(dev.byte(r.DIAG+1))
   d.sof(dev,1250,3);d.ack(dev,1270,16)
   assert dev.byte(r.DIAG+1)==counts[-1]+1
 assert counts==([4,3] if old else [1,0])
 recovered=[]
 for phase in (9,121):
  for start in (4,8,12,16,20):
   with w.setup(b,im) as m:
    def mark(k,t):w.legacy_marker(m,k,phase,t=t,tag=0xdc if old else 0xdd)
    for k in (224,228,232,236):mark(k,1000+k*125)
    w.boundary(m,30520);w.boundary(m,30646)
    for k in range(start,max(20,start+12)+1,4):mark(k,60000+125*k)
    expected=start<=(8 if old else 16)
    assert bool(w.stats(m)[10])==expected,(phase,start,old,w.stats(m))
    assert w.stats(m)[6:8]==(1,1)
    if expected:recovered.append([phase,start])
    if not old:
     w.boundary(m,60020+125*k)
     if expected:
      for j in (k+4,k+8,k+12):mark(j,60000+125*j)
      assert w.stats(m)[4] and not w.stats(m)[10]
      w.boundary(m,60020+125*j)
      assert w.stats(m)[6:8]==(2,2)
 return dict(same_sof_counts=counts,recovery=recovered)
out={'model_only':True}
for name,f,builder,old in [('W86',firmware86,receiver36.build36,True),('W87',w,r.build37,False)]:
 b,im=f.build()
 out[name]=run(builder()[1],f,im,b,old)
print(out)
(w.LAB/'reacquire.json').write_text(json.dumps(out,indent=2))

