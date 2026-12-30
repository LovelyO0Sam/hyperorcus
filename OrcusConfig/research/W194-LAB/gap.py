import firmware87
"""Compare real W81 and W87 Thumb hooks, including simultaneous USB/TIMER gaps."""
import full87 as suite
from integration71 import setup71,cmd,sof,tick,TIMER
from firmware87 import *
from itertools import product
from unicorn import UC_HOOK_CODE
sys.path.append(str(LAB.parent/'W81-R31-FAST-DIAG-LAB'))
import firmware81,firmware87
from unicorn.arm_const import UC_ARM_REG_APSR,UC_ARM_REG_PRIMASK

def spi_cost(b,im):
 with setup71(b,im) as m:
  start=0xe06d7dc
  m.setreg('r2',D+80);m.uc.mem_write(D+80,b'\x06')
  m.setreg('r3',0xe07eee1);m.ends.add(0xe07eee0)
  tr=[];m.add_hook(UC_HOOK_CODE,lambda u,p,z,d:tr.append(p))
  m.run(start)
  assert m.reg('r1')==6 and m.reg('sp')==S.LAYOUT.stack
  return len(tr)

def run(f):
 b,im=f.build()
 n=0
 for t,gap,late,mask in product((1000,2**32-80,2**52-80),(-1,0,62,63,125,187,188,250,5000,2**32+125),(10,60),(0,1)):
  with setup71(b,im) as m:
   assert cmd(m,q=f.packet(kind='arm'))[0]==160
   sof(m,t,16384);tick(m,t+40,10)
   assert m.u32(D+24)==129
   sof(m,t+gap,0)
   reject=f is firmware87 and not 63<=gap<=187
   assert (m.u32(D+20)==0)==reject,(t,gap)
   tick(m,t+gap+40,late,mask)
   if reject and late==60:
    assert m.u32(TIMER+0x540)==129 and m.u32(D+24)==129
    tick(m,t+gap+80,10,mask)
   assert m.u32(TIMER+0x540)==(115 if reject else 129)
   if reject:
    assert not m.u32(D+24) and cmd(m,'arm')[0]==160
    tick(m,t+gap+100,10);assert m.u32(TIMER+0x540)==115
   n+=1
 with setup71(b,im) as m:
  other=firmware81 if f is firmware87 else firmware87
  for op in ('arm','play','soak','stop'):
   assert cmd(m,q=other.packet(kind=op))[0]==163 and not m.u32(D+20)
 return dict(cases=n,spi_to_callback=spi_cost(b,im),cross_version_rejects=4)

if __name__=='__main__':
 out=dict(W81=run(firmware81),W166=run(firmware87),model_only=True)
 assert out['W166']['spi_to_callback']==6
 (LAB/'gap.json').write_text(json.dumps(out,indent=2))
 print(out)
