"""Execute the actual continuous R41 code. Prime the reference before arming."""
import dual as d, json, hashlib
from pathlib import Path
import pair
r=d.r
_,im,layout=r.build37()
cases=0
for delay in (0,1,8,16,32,56):
 with d.setup(im) as m:
  for phase in range(125):
   t=100000+phase*2000
   d.sof(m,t-125,255);d.sof(m,t,256)
   assert d.request(m,1)[0]==160
   for k in range(1,5):
    base=t+125*k
    d.sof(m,base,256+k)
    a=d.ack(m,base+(phase+delay)%125,delay)
    assert m.byte(r.DIAG)&127==phase
    assert a[0]==(5 if k==4 else 2)
   assert a[2:6]==bytes([168,225,phase,4])
   assert d.request(m,2)[0]==160
   cases+=1
rows=[]
with d.setup(im) as m:
 d.sof(m,9875,255);d.sof(m,10000,256)
 assert d.request(m,1,magic=0x3852)[0]==163
 for k in range(1,253):
  t=10000+125*k;d.sof(m,t,256+k)
  a=d.ack(m,t+20,16)
  if k%4==0:
   assert a[2:6]==bytes([168,225,4,k])
   rows.append((t+60,a.hex()))
hexdata=pair.hid.render_image(im,pair.T.IMAGES['receiver_cpurad'])
Path('R42.hex').write_bytes(hexdata)
assert pair.Image(Path('R42.hex')).mem==im.mem
Path('pair.json').write_text(json.dumps(dict(sha256=hashlib.sha256(hexdata).hexdigest(),sweep=cases,acks=rows,layout=layout),indent=2))
print('PASS',cases,len(rows))
