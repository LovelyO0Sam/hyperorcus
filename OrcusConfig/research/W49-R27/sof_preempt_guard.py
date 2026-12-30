"""Original priority-byte evidence and synthetic higher-priority SOF replay.
This is all original/native Thumb execution on mocked MMIO, not live IRQ timing.
"""
from replay import *
from start_deadline import load
from split_timer_replay import BUSY,spi
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_BASEPRI,UC_ARM_REG_PRIMASK
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
import itertools

def priorities():
 im=Image(T.IMAGES['mouse'].path);assert im.u32(0xe0676c8)==0xe06dce9
 assert im.u32(0xe0670e0)==0x23004b51 and im.u32(0xe0670f0)==0x23003a85
 assert im.u32(0xe067258)==0xe075985 # 0x86 generic vector
 with Arm(im,layout=S.LAYOUT) as m:
  assert m.u32(0x23007fd0+8*0x86+4)==0xe0782e5
  assert m.u32(0x23007fd0+8*0x182+4)==0xe084e35
  m.uc.mem_map(0xe000e000,4096);out=[]
  m.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,n,v,x:out.append((p,n,v)),begin=0xe000e400,end=0xe000e600)
  result={}
  for irq,prio,expected in [(0x1a2,-4,0xe0),(0x28,-4,0xe0),(0x2c,-4,0xe0),(0x86,1,0x80),(0x182,1,0x80)]:
   out.clear();m.run(0xe075828,irq,prio&0xffffffff,0)
   assert out==[(0xe000e400+irq,1,expected)];result[hex(irq)]=hex(expected)
 return result

def setup_stage(m,st,fn,mode,t):
 stages=[(46,48,2),(50,52,2),(91,92,1),(96,104,8),(106,0,0)]
 if mode>=13:stages[2:2]=[(56,58,0 if (fn.get('conditional_track') or fn.get('passive_probe') and mode in (13,14)) else 2),(74,0,0),(84,0,0)]
 for now,end,n in stages:
  if now==t:break
  trigger(m,fn['irq'],st,now)
  if n:complete(m,st,end,n)
 st['now']=t;m.put32(TIMER+0x144,1)

def finish(m,st,fn,sensor,t,launched):
 if launched:
  n=1 if t==91 else 8 if t==96 else 2
  complete(m,st,t+2,n)
 # Same restore path as the original regression; no device operation.
 m.run(fn['service']);m.put32(TIMER+0x304,0x10000);m.run(fn['worker'])
 assert sensor.reg==sensor.initial and m.byte(FLAG+2)==0 and not m.byte(BUSY)

def check(new):
 oldpath=HERE.parent/'W40-R27';old=load('w40_sof_old',oldpath/'mouse23.py').mouse();oldinit=load('w40_sof_replay',oldpath/'replay.py').init
 ob,oi,of,_=old;b,im,fn,_=new
 oldbad=0;newcases=0;masked_launch=0;maskcases=0
 # Pinned source locations for W40's real BLX and compare write instructions.
 old_targets={'before':0xe086f6a,'after':0xe086f92,'wrap':0xe086fe4}
 pub=b.symbols['w41_publish_compare'];entry=b.symbols['w16_split_timer_step'];size=next(x['bytes'] for x in b.allocations if x['name']=='w16_split_timer_step')
 with Arm(im,layout=S.LAYOUT) as m:
  md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);ins=list(md.disasm(bytes(m.uc.mem_read(entry,size)),entry))
 before=next(i.address for i in ins if i.mnemonic=='mrs' and i.op_str=='r8, basepri')
 rearm=next(i.address for i in ins if i.mnemonic=='mrs' and i.op_str=='r8, primask')
 launch=next(i.address for i in ins if i.mnemonic=='bl' and i.op_str=='#0xe06dc34')
 read_motion=next(i.address for i in ins if i.mnemonic=='push' and i.op_str=='{r1, lr}')
 for mode in (1,11,13,15):
  stages=[46,50,91,96,106] if mode<13 else [46,50,56,74,84,91,96,106]
  for t in stages:
   phases=('before','after') if t in (46,50,56,91) else ('wrap',) if t==106 else ('after',)
   for phase in phases:
    for label,c,runner in [('old',old,oldinit),('new',new,init)]:
     cb,ci,cf,_=c
     with Arm(ci,layout=S.LAYOUT) as m:
      if mode>=11:m.uc.mem_map(0x5f938000,4096)
      st,sensor=runner(m,ci,cf,mode);ref(m,st,cf,1,1);setup_stage(m,st,cf,mode,t)
      n=len(st['starts']);target=old_targets[phase] if label=='old' else read_motion if cf.get('conditional_track') and t==56 and phase=='before' else before if phase=='before' else rearm
      assert m.preempt((cf['irq'],()),(cf['sof'],(10,)),target)
      launched=len(st['starts'])>n;assert m.byte(FLAG+16)==1 and not m.byte(FLAG+12)
      if label=='old':
       assert m.u32(TIMER+0x544)!=0
       if phase=='before':assert launched
       oldbad+=1
      else:
       assert m.u32(TIMER+0x544)==0 and m.byte(FLAG+13)==0
       if phase=='before':assert not launched
       finish(m,st,cf,sensor,t,launched);newcases+=1
 # Inspect actual BASEPRI and PRIMASK through clean native launches and
 # restoration. No hardware interrupt delivery is modeled by Unicorn.
 for mode,base,mask in itertools.product((1,15,16),(0,0x40,0xa0),(0,1)):
  with Arm(im,layout=S.LAYOUT) as m:
   if mode>=11:m.uc.mem_map(0x5f938000,4096)
   st,sensor=init(m,im,fn,mode);ref(m,st,fn,1 if mode%2 else 3,1)
   m.uc.reg_write(UC_ARM_REG_BASEPRI,base);m.uc.reg_write(UC_ARM_REG_PRIMASK,mask);hit=[];publication=[]
   def code(u,a,n,x):
    if a==launch:hit.append(u.reg_read(UC_ARM_REG_BASEPRI));assert u.reg_read(UC_ARM_REG_PRIMASK)==mask
   def cc(u,a,p,n,v,x):
    if v==50:publication.append(u.reg_read(UC_ARM_REG_PRIMASK))
   m.uc.hook_add(UC_HOOK_CODE,code);m.uc.hook_add(UC_HOOK_MEM_WRITE,cc,begin=TIMER+0x544,end=TIMER+0x544)
   trigger(m,fn['irq'],st,46)
   assert hit==[min(base,0x80) if base else 0x80] and publication==[1]
   assert m.uc.reg_read(UC_ARM_REG_BASEPRI)==base and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
   masked_launch+=1;maskcases+=1
 return dict(static_priority_encoded=priorities(),old_revoked_compare_cases=oldbad,new_revoked_compare_cases=newcases,native_basepri_launch_cases=masked_launch,mask_preservation_cases=maskcases,hardware_tested=False,irq_input_order_synthetic=True)
if __name__=='__main__':print(check(mouse()))
