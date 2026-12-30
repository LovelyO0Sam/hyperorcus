from firmware import *
from integration71 import setup71,cmd,sof,tick
from itertools import product
def check():
 b,im=build();count=0
 for kind,target,lease in [('arm75',75,16384),('arm81',81,16384),('arm87',87,16384),('arm90',90,16384),('soak',87,240000),('play',87,14400000)]:
  for stop in (False,True):
   with setup71(b,im) as m:
    assert cmd(m,kind)[0]==160;assert m.u32(D+20)==lease and m.byte(D+33)==target,(kind,m.u32(D+20),m.byte(D+33))
    sof(m,1000);tick(m,1040,10);assert m.u32(D+20)==lease-1 and m.u32(D+24)==129
    if stop:assert cmd(m,'stop')[0]==160
    else:m.put32(D+20,1)
    sof(m,1125);tick(m,1165,10)
    assert m.u32(D+20)==m.u32(D+24)==0 and m.u32(M.TIMER+0x540)==115
    count+=1
 for off in (0,1,9,255):
  with setup71(b,im) as m:
   q=bytearray(packet(kind='arm'));q[12]=(MAGIC+off)&255
   assert cmd(m,q=bytes(q))[0]==163 and m.u32(D+20)==0
 return count
if __name__=='__main__':
 n=check();print('PASS',n,'duration/target combinations plus malformed requests');(LAB/'lease.json').write_text(json.dumps(dict(cases=n,physical_tested=False,model_only=True),indent=2))
