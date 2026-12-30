from discriminator import evaluate,response
import json
def events(ts):return [dict(time_us=t,event=k) for t,k in sorted(ts)]
def feed(period,latch):
 e=[10+i*period for i in range(10002)]
 sof=[125*i for i in range(int(e[-1]/125)+2)]
 m=[t+2 for t in e]
 if latch:
  # First exposure after SPI clear, not every frame.
  m=[t for i,t in enumerate(m) if i==0 or int(t//125)>int(m[i-1]//125)]
 return events([(x,'sof') for x in sof]+[(x,'spi_start') for x in sof]+[(x,'exposure_end') for x in e]+[(x,'motion_fall') for x in m])
out=[]
for period in (50,93.75,125):
 for latch in (True,False):
  r=evaluate(feed(period,latch))
  assert r['motion_one_per_cell_10k']==(not latch or period==125)
  assert not r['sensorlock_verified']
  if period<125:assert max(r['exposures_per_sof'])>1
  out.append(dict(period=period,latch=latch,result=r))
for delta,step in [(-3.75,0),(0,4),(0,0)]:
 r=response(events([(i*50+max(i-40,0)*delta+(step if i>=40 else 0),'exposure_end') for i in range(80)]+[(1970,'commit')]))
 assert r['period_change_us']==delta and r['crossing_residual_us']==step
 out.append(r)
with open('discriminator.json','w') as f:json.dump(dict(synthetic_only=True,cases=out),f,indent=2)
print('PASS 6 edge patterns and 3 independent optical transition models')
