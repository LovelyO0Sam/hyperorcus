"""Real Thumb compare-publication race, synthetic timer advancement only.""" 
from sof_preempt_guard import *
from unicorn.arm_const import UC_ARM_REG_PRIMASK

def check(new):
 oldpath=HERE.parent/'W41-R27'
 old=load('w41_deadline_old',oldpath/'mouse23.py').mouse()
 oldinit=load('w41_deadline_replay',oldpath/'replay.py').init
 counts=dict(old_stale_publish=0,new_pending_irq_safe=0,new_late_capture_rejected=0,new_boundary_success=0)
 for mode in (1,11,13,15):
  times=[46,50,91,96,106] if mode<13 else [46,50,56,74,84,91,96,106]
  for t,target in zip(times,times[1:]):
   for cand,runner,case,mask in [(old,oldinit,'pending',0),(new,init,'pending',0),
      (new,init,'late',0),(new,init,'late',1),(new,init,'boundary',0),(new,init,'boundary',1)]:
    b,im,fn,_=cand;pub=b.symbols['w41_publish_compare']
    with Arm(im,layout=S.LAYOUT) as m:
     if mode>=11:m.uc.mem_map(0x5f938000,4096)
     st,sensor=runner(m,im,fn,mode);ref(m,st,fn,1,1)
     setup_stage(m,st,fn,mode,t)
     step=b.symbols['w16_split_timer_step']
     size=next(x['bytes'] for x in b.allocations if x['name']=='w16_split_timer_step')
     md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
     ins=list(md.disasm(bytes(m.uc.mem_read(step,size)),step))
     before=next((i.address for i in ins if i.mnemonic=='mrs' and i.op_str=='r8, primask'),None)
     m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
     delayed=[];writes=[]
     def inject(u,a,n,x):
      if case=='pending' and a==pub:
       # Time-only model for a priority 0x80 USB event arriving after
       # the initial captured deadline check. PRIMASK defers it.
       delayed.append(u.reg_read(UC_ARM_REG_PRIMASK))
       if not delayed[-1]:st['now']=target
      if case in ('late','boundary') and a==before:
       delayed.append(u.reg_read(UC_ARM_REG_PRIMASK))
       st['now']=target-1 if case=='late' else target-2
     def write(u,access,a,n,v,x):
      if v==target:writes.append((st['now'],u.reg_read(UC_ARM_REG_PRIMASK)))
     m.uc.hook_add(UC_HOOK_CODE,inject);m.uc.hook_add(UC_HOOK_MEM_WRITE,write,begin=TIMER+0x544,end=TIMER+0x544)
     prior=len(st['starts']);trigger(m,fn['irq'],st,t)
     assert len(delayed)==1 and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask,(mode,t,case,mask,delayed)
     if cand is old:
      assert writes==[(target,1)] and not m.byte(FLAG+16)
      counts['old_stale_publish']+=1
     elif case=='late':
      assert not writes and m.byte(FLAG+16)==1 and not m.byte(FLAG+12) and m.u32(TIMER+0x544)==0
      finish(m,st,fn,sensor,t,len(st['starts'])>prior)
      counts['new_late_capture_rejected']+=1
     else:
      assert writes==[(t if case=='pending' else target-2,1)] and not m.byte(FLAG+16)
      if case=='pending':assert delayed==[1]
      counts['new_pending_irq_safe' if case=='pending' else 'new_boundary_success']+=1
 return dict(**counts,hardware_tested=False,source='native Thumb and synthetic time-only IRQ delay',
             note='Does not guarantee CC write completes before an independently advancing timer or exclude NMI.')
if __name__=='__main__':print(check(mouse()))
