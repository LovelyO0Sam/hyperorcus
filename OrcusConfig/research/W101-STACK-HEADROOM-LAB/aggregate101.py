"""Native repeated-entry aggregate test with explicit modeled core register values."""
import ctypes,json
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from stack_probe101 import module as f,build
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PC
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
b,im=build();S=f.S;D=f.D;Arm=f.Arm;ENTRY=0xe06dc34
addr=b.symbols['stack_entry101'];size=next(x['bytes'] for x in b.allocations if x['name']=='stack_entry101')
dec=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
special={}
for i in dec.disasm(im.get(addr,size),addr):
 if i.mnemonic=='mrs':
  reg,kind=i.op_str.split(', ')
  if kind in ('ipsr','control','msplim','psplim'):special[i.address]=(reg,kind)
samples=[(1,512),(2,64),(4,100),(4,300),(1,None)]
with Arm(im,layout=S.LAYOUT) as m:
 m.stub(0xe0745bc,1);m.run(b.symbols['init65'],2);m.put32(D+36,80)
 m.ends.add(ENTRY+4)
 cur=[1,512]
 def hook(u,a,z,d):
  if a not in special:return
  ctx,head=cur;limit=0 if head is None else S.LAYOUT.stack-32-head
  vals={'ipsr':31 if ctx==1 else 0,'control':2 if ctx==4 else 0,'msplim':limit,'psplim':limit}
  reg,kind=special[a];m.setreg(reg,vals[kind]);m.uc.reg_write(UC_ARM_REG_PC,(a+4)|1)
 m.uc.hook_add(UC_HOOK_CODE,hook)
 for i in range(80):
  cur[:]=samples[i//16];m.setreg('sp',S.LAYOUT.stack);m.run(ENTRY)
  assert m.reg('sp')==S.LAYOUT.stack-32
 assert [m.u32(D+x) for x in range(0,48,4)]==[5,4,64,100,2,2,1,512,300,0,300,7]
 old=bytes(m.uc.mem_read(D,72))
 m.setreg('sp',S.LAYOUT.stack);m.run(ENTRY)
 assert bytes(m.uc.mem_read(D,72))==old
print(json.dumps(dict(model_only=True,physical_tested=False,entries=80,samples=5,valid=4,invalid=1,msp_min=64,msp_max=512,psp_min=100,psp_max=300,context_mask=7,budget_zero_no_more_writes=True),indent=2))
