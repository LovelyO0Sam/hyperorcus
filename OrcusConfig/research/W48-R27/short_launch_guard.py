"""Native Thumb short START precheck. Synthetic time advances only.""" 
from sof_preempt_guard import *

def boundary(cand,runner,mode,t,case,base=0,mask=0):
 b,im,fn,_=cand
 with Arm(im,layout=S.LAYOUT) as m:
  if mode>=11:m.uc.mem_map(0x5f938000,4096)
  st,sensor=runner(m,im,fn,mode);ref(m,st,fn,1 if mode%2 else 3,1)
  setup_stage(m,st,fn,mode,t)
  step=b.symbols['w16_split_timer_step']
  size=next(x['bytes'] for x in b.allocations if x['name']=='w16_split_timer_step')
  md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
  ins=list(md.disasm(bytes(m.uc.mem_read(step,size)),step))
  before=next(i.address for i in ins if i.mnemonic=='mrs' and i.op_str=='r8, basepri')
  m.uc.reg_write(UC_ARM_REG_BASEPRI,base);m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
  seen=[];starts=[];native=[];count=[0]
  def code(u,a,n,x):
   count[0]+=1
   if a==before:
    seen.append(1)
    if case=='period':m.put32(TIMER+0x140,1) # matching phase, stale epoch
    else:st['now']=t+case
   if a==0xe06dc34:native.append((m.reg('r0'),m.reg('r1'),u.reg_read(UC_ARM_REG_BASEPRI)))
  def spi_start(u,access,a,n,v,x):
   if v==1:starts.append((st['now'],count[0]))
  m.uc.hook_add(UC_HOOK_CODE,code);m.uc.hook_add(UC_HOOK_MEM_WRITE,spi_start,begin=spi,end=spi)
  prior=len(st['starts']);trigger(m,fn['irq'],st,t)
  assert seen==[1] and m.uc.reg_read(UC_ARM_REG_BASEPRI)==base and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
  launched=len(st['starts'])>prior
  assert bool(starts)==launched==bool(native),(mode,t,case,native,starts,st['starts'])
  if launched:assert native[0][2]==(min(base,0x80) if base else 0x80)
  else:
   assert m.byte(FLAG+16)==1 and not m.byte(FLAG+12) and m.u32(TIMER+0x544)==0
   finish(m,st,fn,sensor,t,False)
  return dict(launched=launched,args=native[0][:2] if launched else None,data=st['starts'][prior] if launched else None,
              ins_to_start=starts[0][1] if launched else None)

def check(new):
 oldpath=HERE.parent/'W42-R27';old=load('w42_short_old',oldpath/'mouse23.py').mouse();oldinit=load('w42_short_replay',oldpath/'replay.py').init
 counts=dict(old_late_launch=0,old_rollover_launch=0,new_rejected=0,new_boundary_success=0)
 paths=[]
 for mode in (1,11,12,13,14,15,16):
  for t in ([46,50,91] if mode<13 else [46,50,56,91]):
   baseline=boundary(old,oldinit,mode,t,0)
   assert baseline['launched']
   for case in (2,'period'):
    got=boundary(old,oldinit,mode,t,case);assert got['launched']
    counts['old_late_launch' if case==2 else 'old_rollover_launch']+=1
   if new[2].get('passive_probe') and mode in (13,14) and t==56:continue # new GPIO-only stage independently tested in probe_gate_replay
   for base,mask in ((0,0),(0x40,0),(0xa0,0),(0,1)):
    for case in (0,1,2,-1,'period'):
     got=boundary(new,init,mode,t,case,base,mask)
     if case in (0,1):
      expected_args,expected_data=((0x40c0,1),'c040') if new[2].get('passive_probe') and mode in (13,14) and t==50 else (baseline['args'],baseline['data'])
      assert got['launched'] and got['args']==expected_args and got['data']==expected_data,(mode,t,case,got,expected_args,expected_data)
      counts['new_boundary_success']+=1
      if case==0 and base==0 and mask==0:paths.append(dict(mode=mode,phase=t,old_instructions=baseline['ins_to_start'],new_instructions=got['ins_to_start']))
     else:
      assert not got['launched'];counts['new_rejected']+=1
 return dict(**counts,normal_paths=paths,hardware_tested=False,guard_before_native_spi_setup_not_hardware_start=True)
if __name__=='__main__':print(check(mouse()))
