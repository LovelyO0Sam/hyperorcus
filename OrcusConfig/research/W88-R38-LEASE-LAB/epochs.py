"""Compare W82/R32 and W83/R33 at the real callbacks, without device I/O."""
import full87
from integration71 import setup71,cmd,sof,tick,TIMER
import firmware87 as f
import sys,json,itertools
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PRIMASK
sys.path.append(str(f.LAB.parent/'W82-R32-GAP-LAB'))
import firmware82
def wired(mod):
 b,im=mod.build();n=0
 for epochs,mask,late,age in itertools.product((0,1,2,4,32),(0,1),(10,60),(0,60,124)):
  with setup71(b,im) as m:
   tr=[];h=m.uc.hook_add(UC_HOOK_CODE,lambda u,p,z,d:tr.append(p))
   assert tick(m,10,10,mask)==[];m.uc.hook_del(h)
   assert cmd(m,q=mod.packet(kind='arm'))[0]==160
   sof(m,1000);tick(m,1000,10,mask)
   for i in range(epochs):sof(m,1125+125*i,8+i)
   t=1000+epochs*125+age;tick(m,t,late,mask)
   release=mod is f and epochs!=1
   assert (m.u32(f.D+20)==0)==release,(epochs,age)
   if release:
    if late==60:
     assert m.u32(f.D+24)==121,(epochs,age,m.u32(f.D+24),m.u32(f.D+28),m.u32(TIMER+0x540))
     tick(m,t+125,10,mask)
    assert m.u32(f.D+24)==0 and m.u32(TIMER+0x540)==115
   n+=1
 return dict(cases=n,idle_timer_instructions=len(tr),aborts_on_reused_or_skipped_epoch=mod is f)
out=dict(W82=wired(firmware82),W87=wired(f),model_only=True)
print(out);assert out['W87']['idle_timer_instructions']==8
(f.LAB/'epochs.json').write_text(json.dumps(out,indent=2))
