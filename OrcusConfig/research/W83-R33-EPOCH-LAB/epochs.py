"""Compare W82/R32 and W83/R33 at the real callbacks, without device I/O."""
import full83
from integration71 import setup71,cmd,sof,tick,TIMER
import firmware83 as f,verify33 as v
import sys,json,itertools
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PRIMASK
sys.path.append(str(f.LAB.parent/'W82-R32-GAP-LAB'))
import firmware82,verify32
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
def receiver(mod):
 _,im,_=mod.build30();n=0
 for op,mask,base in itertools.product((1,3,5),(0,1),(1000,2**32-32)):
  with mod.setup(im) as m:
   m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
   assert mod.request(m,op)[0]==160
   mod.time(m,base,40)
   m.run(mod.CODE,0,0,0,(op//2+1)%3)
   assert mod.state(m)&127==127
   for age in (40,41,124):
    m.put32(mod.GRTC,(base+age)&0xffffffff);m.put32(mod.GRTC+4,(base+age)>>32)
    m.run(mod.CODE,0,0,0,op//2)
    assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
   s=mod.state(m);assert ((s>>8)&63,s&127)==((1,40) if mod is v else (3,124))
   mod.time(m,base+125,3);m.run(mod.CODE,0,0,0,op//2)
   assert (mod.state(m)>>8)&63==(2 if mod is v else 4)
   n+=1
 return dict(cases=n,samples_from_one_sof=1 if mod is v else 3)
if __name__=='__main__':
 out=dict(W82=wired(firmware82),W83=wired(f),R32=receiver(verify32),R33=receiver(v),model_only=True)
 print(out);assert out['W83']['idle_timer_instructions']<out['W82']['idle_timer_instructions']
 (f.LAB/'epochs.json').write_text(json.dumps(out,indent=2))
