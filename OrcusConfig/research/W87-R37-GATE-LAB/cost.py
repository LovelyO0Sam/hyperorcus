"""Instruction traces, not wall time. Compare identical native radios and prepared queues."""
import verify87 as w
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PRIMASK
import sys,json
sys.path.append(str(w.LAB.parent/'W86-R36-STREAM-LAB'))
import firmware86 as old
import firmware87 as new
def trace(m,call):
 masks=[]
 def hook(u,p,s,d):masks.append(m.uc.reg_read(UC_ARM_REG_PRIMASK))
 h=m.uc.hook_add(UC_HOOK_CODE,hook)
 call()
 m.uc.hook_del(h)
 assert not m.uc.reg_read(UC_ARM_REG_PRIMASK)
 return [len(masks),sum(masks)]
def profile(mod,phase):
 b,im=mod.build()
 with w.setup(b,im) as m:
  info={}
  info['default_ack']=trace(m,lambda:w.legacy_marker(m,4,phase,t=1200,length=2))
  info['idle_boundary']=trace(m,lambda:w.boundary(m,1300))
  for k in (4,8,12,16,20):
   info['queue_tag']=trace(m,lambda:w.legacy_marker(m,k,phase,tag=0xdc if mod is old else 0xdd))
  info['apply_irq']=trace(m,lambda:w.boundary(m,3520))
  assert m.u32(w.R_TIMER+0x54c)==(126 if phase==121 else 124)
  info['restore_irq']=trace(m,lambda:w.boundary(m,3646 if phase==121 else 3644))
  assert w.stats(m)[6:8]==(1,1)
  return info
if __name__=='__main__':
 out=dict(fields=['instructions','primask_masked'],W86_early=profile(old,121),W87_early=profile(new,121),W87_late=profile(new,9),model_only=True)
 print(out);(w.LAB/'cost.json').write_text(json.dumps(out,indent=2))
