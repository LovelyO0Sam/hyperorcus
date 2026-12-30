"""Synthetic competing IRQ at the data-stage commit, real Thumb and PRIMASK."""
from replay import *
from split_timer_replay import spi,rx,BUSY
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PRIMASK

def check(candidate):
 _,im,fn,_=candidate;cases=0;masked_counts=[]
 for mode in (1,11,12,13,14,15,16):
  for mask in (0,1):
   for kind in ('clean','preexisting_fault','late','competing_irq'):
    with Arm(im,layout=S.LAYOUT) as m:
     if mode>=11:m.uc.mem_map(0x5f938000,4096)
     st,sensor=init(m,im,fn,mode);ref(m,st,fn,1 if mode%2 else 3,1)
     steps=[(46,48,2),(50,52,2),(91,92,1)]
     if mode>=13:steps=steps[:2]+[(56,58,0 if (fn.get('conditional_track') or fn.get('passive_probe') and mode in (13,14)) else 2),(74,0,0),(84,0,0)]+steps[2:]
     for t,e,n in steps:
      trigger(m,fn['irq'],st,t)
      if n:complete(m,st,e,n)
     prefix=len(st['starts']);m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
     caps=[0];count=[0];pending=[False];delivered=[False];launch=[]
     def desc(u,a,p,n,v,x):
      if v==8 and kind=='preexisting_fault':byte(m,FLAG+16,1)
      if v==8 and kind=='late':st['now']=99
     def capture(u,a,p,n,v,x):
      if v!=1:return
      caps[0]+=1
      if caps[0]==2 and kind=='competing_irq':
       assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==1
       pending[0]=True
     def code(u,a,n,x):
      if not mask and u.reg_read(UC_ARM_REG_PRIMASK):count[0]+=1
      if pending[0] and not delivered[0] and not u.reg_read(UC_ARM_REG_PRIMASK):
       # A configurable software IRQ is deferred until unmask. Model its
       # fault side effect only after the real CPU has restored PRIMASK.
       assert launch==[0];byte(m,FLAG+16,1);delivered[0]=True
     def start(u,a,p,n,v,x):
      if v==1:
       assert u.reg_read(UC_ARM_REG_PRIMASK)==1
       launch.append(m.byte(FLAG+16))
     m.uc.hook_add(UC_HOOK_MEM_WRITE,desc,begin=spi+0x740,end=spi+0x740)
     m.uc.hook_add(UC_HOOK_MEM_WRITE,capture,begin=TIMER+0x48,end=TIMER+0x48)
     m.uc.hook_add(UC_HOOK_MEM_WRITE,start,begin=spi,end=spi)
     m.uc.hook_add(UC_HOOK_CODE,code)
     trigger(m,fn['irq'],st,96)
     assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask,(mode,mask,kind)
     if not mask:masked_counts.append(count[0])
     if kind in ('clean','competing_irq'):
      assert len(st['starts'])==prefix+1 and launch==[0]
      if kind=='competing_irq':assert pending[0] and delivered[0]==(mask==0)
      if kind=='competing_irq' and mask==0:
       assert m.byte(FLAG+16)==1
       complete(m,st,104,8);trigger(m,fn['irq'],st,106)
       m.run(fn['service']);m.put32(TIMER+0x304,0x10000);m.run(fn['worker']);assert sensor.reg==sensor.initial
      else:
       complete(m,st,104,8);trigger(m,fn['irq'],st,106);stop(m,fn,sensor)
     else:
      assert len(st['starts'])==prefix and not launch and m.byte(FLAG+16) and not m.byte(BUSY)
      m.run(fn['service']);m.put32(TIMER+0x304,0x10000);m.run(fn['worker']);assert sensor.reg==sensor.initial
     cases+=1
 return dict(cases=cases,entry_primask_preserved=True,competing_configurable_interrupt_deferred=True,maximum_masked_instruction_count=max(masked_counts),physical_mask_duration_measured=False,hardware_trigger=False)
if __name__=='__main__':print(check(mouse()))
