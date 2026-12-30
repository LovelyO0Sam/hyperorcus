"""Drifting and reversing synthetic clock, with native R36 ACK and W86 IRQ."""
import dual as d
from dual import w,r,RT
import json
def run(rx,b,im,ppm,flip,drop):
 with d.setup(rx) as dev,w.setup(b,im) as m:
  assert d.request(dev,1)[0]==160
  phase=free=3.;prior=None;periods=[];history=[]
  for k in range(1,256):
   step=125*ppm*1e-6*(-1 if flip and k>127 else 1)
   phase+=step;free+=step
   event=10000+125*k+round(phase)
   now=event+16;cur=(now-10000)//125
   if prior is None:prior=cur-2
   for j in range(prior+1,cur+1):d.sof(dev,10000+125*j,j)
   prior=cur;a=d.ack(dev,now,16)
   if k%4:assert a[0]==2;continue
   assert a[0]==5 and a[2:6]==bytes([168,r.MARKER,round(phase)%125,k])
   history.append(round(phase,4))
   if drop and k%28==0:continue
   w.legacy_marker(m,k,a[4],t=now+40,tag=a[3])
   w.boundary(m,now+60)
   period=m.u32(RT+0x54c)
   if period!=125:
    assert period in (124,126)
    periods.append(period);phase+=period-125
    w.boundary(m,now+60+period)
    assert not w.stats(m)[4] and m.u32(RT+0x54c)==125
  assert w.stats(m)[6]==w.stats(m)[7]==len(periods)<=8
  if flip:assert set(periods)=={124,126}
  else:assert abs(phase-3)<abs(free-3)
  return dict(ppm=ppm,reverse=flip,loss_every_7th=drop,free_final=round(free,4),final=round(phase,4),periods=periods,peak_error=max(abs(x-3) for x in history))
if __name__=='__main__':
 _,rx,_=r.build36();b,im=w.build()
 rows=[run(rx,b,im,p,f,l) for p in (-240,-200,200,240) for f in (False,True) for l in (False,True)]
 out=dict(model_only=True,cases=rows)
 (w.LAB/'drift.json').write_text(json.dumps(out,indent=2))
 print(len(rows),max(abs(row['final']-3) for row in rows),max(row['peak_error'] for row in rows))
