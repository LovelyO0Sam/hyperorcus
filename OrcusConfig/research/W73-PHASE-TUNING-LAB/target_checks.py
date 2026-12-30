from firmware import *
from integration71 import setup71,cmd,sof,tick
from native_core import oracle
import model
def check():
 b,im=build();cases=0
 for target in (75,81,87,90):
  for age in range(0,125,5):
   with setup71(b,im) as m:
    assert cmd(m,'arm'+str(target))[0]==160
    assert m.byte(D+33)==target and m.byte(D+32)==4
    sof(m,1000);writes=tick(m,1000+age,10)
    val=oracle(age,10,115,3,16384,0,1,target)[0]
    assert m.u32(M.TIMER+0x540)==val,(target,age,val,writes)
    assert cmd(m,'stop')[0]==160;tick(m,1200,10)
    assert m.u32(M.TIMER+0x540)==115 and m.u32(D+24)==0
    cases+=1
 # Invalid explicit command must not arm, and unavailable target must restore.
 with setup71(b,im) as m:
  q=bytearray(packet(kind='arm'));q[12]=0x4e
  assert cmd(m,q=bytes(q))[0]==163 and m.u32(D+20)==0
  assert cmd(m,'arm87')[0]==160
  sof(m,1000);tick(m,1040,10);m.uc.mem_write(D+33,b'\x00')
  tick(m,1100,10);assert m.u32(D+20)==m.u32(D+24)==0 and m.u32(M.TIMER+0x540)==115
 results={}
 for t in (75,81,87,90):
  model.TARGET=t;results[t]=model.check()
 return dict(cases=cases,model=results,physical_tested=False,model_only=True)
if __name__=='__main__':
 d=check();(LAB/'targets.json').write_text(json.dumps(d,indent=2));print(d)
