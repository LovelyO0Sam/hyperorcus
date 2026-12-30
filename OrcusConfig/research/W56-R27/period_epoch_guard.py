"""Replay actual Thumb next-compare publication after a modeled CC0 rollover.""" 
from sof_preempt_guard import *

def check(new):
 oldpath=HERE.parent/'W43-R27';old=load('w43_epoch_old',oldpath/'mouse23.py').mouse();oldinit=load('w43_epoch_replay',oldpath/'replay.py').init
 counts=dict(old_pending_publish=0,new_pending_reject=0,new_clean_publish=0,new_wrap_low_reject=0)
 for mode in (1,11,13,15):
  times=[46,50,91,96,106] if mode<13 else [46,50,56,74,84,91,96,106]
  for i,t in enumerate(times):
   target=times[i+1] if i+1<len(times) else 46
   cases=[(old,oldinit,'pending','entry',0),(new,init,'pending','entry',0),(new,init,'pending','pub',0),
          (new,init,'pending','entry',1),(new,init,'pending','pub',1),(new,init,'clean','entry',0),(new,init,'clean','entry',1)]
   if t==106:cases += [(new,init,'low','entry',0),(new,init,'low','entry',1)]
   for cand,runner,case,where,mask in cases:
    b,im,fn,_=cand;pub=b.symbols['w41_publish_compare'];step=b.symbols['w16_split_timer_step']
    size=next(x['bytes'] for x in b.allocations if x['name']=='w16_split_timer_step')
    md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);ins=list(md.disasm(im.get(step,size),step))
    entry=next(x.address for x in ins if x.mnemonic=='mrs' and x.op_str=='r8, primask')
    hookaddr=pub if where=='pub' or cand is old and t==106 else entry
    with Arm(im,layout=S.LAYOUT) as m:
     if mode>=11:m.uc.mem_map(0x5f938000,4096)
     st,sensor=runner(m,im,fn,mode);ref(m,st,fn,1,1);setup_stage(m,st,fn,mode,t)
     m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
     hits=[];writes=[]
     def hook(u,a,n,x):
      if a==hookaddr:
       hits.append(u.reg_read(UC_ARM_REG_PRIMASK))
       if case=='pending':
        st['now']=0
        m.put32(TIMER+0x140,1)
       elif case=='low':st['now']=105
     def write(u,access,a,n,v,x):
      if v==target:writes.append((st['now'],m.u32(TIMER+0x140),u.reg_read(UC_ARM_REG_PRIMASK)))
     m.uc.hook_add(UC_HOOK_CODE,hook);m.uc.hook_add(UC_HOOK_MEM_WRITE,write,begin=TIMER+0x544,end=TIMER+0x544)
     prior=len(st['starts']);trigger(m,fn['irq'],st,t)
     assert len(hits)==1 and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask,(mode,t,case,where,mask,hits)
     if cand is old:
      assert writes==[(0,1,1)] and m.byte(FLAG+12)==1 and not m.byte(FLAG+16)
      counts['old_pending_publish']+=1
     elif case=='clean':
      assert writes==[(t,0,1)] and not m.byte(FLAG+16) and m.byte(FLAG+12)==1
      counts['new_clean_publish']+=1
     else:
      assert not writes and m.byte(FLAG+16)==1 and not m.byte(FLAG+12) and m.u32(TIMER+0x544)==0,(mode,t,case,where,writes)
      finish(m,st,fn,sensor,t,len(st['starts'])>prior)
      counts['new_pending_reject' if case=='pending' else 'new_wrap_low_reject']+=1
 return dict(**counts,hardware_tested=False,hardware_timer_tail_unmeasured=True)
if __name__=='__main__':print(check(mouse()))
