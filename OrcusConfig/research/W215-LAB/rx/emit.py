import dual as d,json
from pathlib import Path
_,im,_=d.r.build37()
assert im.mem==d.w.Image(Path('R42.hex')).mem
rows=[]
with d.setup(im) as m:
 start=2**32-60000
 d.sof(m,start,0)
 for k in range(1,8001):
  t=start+k*125
  d.sof(m,t,k)
  phase=k%19
  a=d.ack(m,t+phase+k%57,k%57)
  if k%4==0:
   assert a[0]==5 and a[4]==phase
   rows.append((t+80,a.hex()))
Path('acks.json').write_text(json.dumps(rows))
