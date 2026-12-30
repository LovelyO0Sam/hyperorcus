"""Do not assume that receiver expiration cancels a queued or applied trim."""
from pathlib import Path
import sys,itertools,json
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'W88-R38-LEASE-LAB'))
from paired88 import d,v,r,w,RT,arm,active
b,im=w.build()
import contextlib
with contextlib.redirect_stdout(sys.stderr):_,rx,_=r.build37()
rows=[]
for phase,gap,when in itertools.product([9,121],[1,4,32,256,4096],['queued','applied']):
 with d.setup(rx) as dev,v.setup(b,im) as m:
  arm(dev,10000,1)
  for k in range(1,21):
   base=10000+125*k
   d.sof(dev,base,k+1)
   now=base+phase
   a=d.ack(dev,now,0)
   if k%4==0:
    assert a[0]==5
    v.legacy_marker(m,a[5],a[4],t=now+40,tag=a[3],length=a[0])
    if v.stats(m)[10]:break
    v.boundary(m,now+60)
  target=124 if phase==9 else 126
  assert v.stats(m)[10]==target
  if when=='applied':
   v.boundary(m,now+60)
   assert v.stats(m)[4]==target
  # Simulate SOF loss and a late resume with no intervening mouse IRQ.
  t=base+125*(gap+1)
  d.sof(dev,t,k+gap+2)
  assert not active(dev) and d.ack(dev,t+phase,0)[0]==2
  before=m.u32(RT+0x54c)
  assert before==(target if when=='applied' else 125)
  v.boundary(m,t+phase+60)
  assert m.u32(RT+0x54c)==125 and not v.stats(m)[4] and not v.stats(m)[10]
  assert v.request(m,2)==(int(when=='applied'),)*2
  rows.append(dict(phase=phase,missed=gap,interrupted=when,before_resume=before,after=125))
print(json.dumps(dict(model_only=True,rf_air_test=False,cases=rows),indent=2))
