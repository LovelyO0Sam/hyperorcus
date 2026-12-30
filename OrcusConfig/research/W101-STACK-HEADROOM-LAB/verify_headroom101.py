"""W101 native instruction replay; CPU stack-limit return values injected in emulator.
This explicitly does not measure a hardware stack or approve any firmware."""
import ctypes,itertools,json
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from stack_probe101 import module as f,build,LAB
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
from unicorn.arm_const import UC_ARM_REG_PC,UC_ARM_REG_APSR,UC_ARM_REG_PRIMASK
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
b,im=build();S=f.S;D=f.D;Arm=f.Arm;ENTRY=0xe06dc34
addr=b.symbols['stack_entry101'];size=next(x['bytes'] for x in b.allocations if x['name']=='stack_entry101')
dec=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
special={}
for i in dec.disasm(im.get(addr,size),addr):
 if i.mnemonic=='mrs':
  reg,kind=i.op_str.split(', ')
  if kind in ('ipsr','control','msplim','psplim'):
   special[i.address]=(reg,kind)
assert set(k for _,k in special.values())=={'ipsr','control','msplim','psplim'}
n=valid=invalid=0
for tagged,budget,ctx,head,mask in itertools.product((0,1),(0,1,15,16),(1,2,4,8),(None,-4,0,3,64,1024,65540),(0,1)):
 with Arm(im,layout=S.LAYOUT) as m:
  m.stub(0xe0745bc,1);m.run(b.symbols['init65'],2);m.put32(D+36,budget)
  if not tagged:m.put32(D+48,0)
  for k in range(13):m.setreg('r'+str(k),0x100+k)
  regs=[m.reg('r'+str(k)) for k in range(13)]
  m.uc.reg_write(UC_ARM_REG_APSR,0xa0000000);m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
  sp=S.LAYOUT.stack-32;limit=0 if head is None else sp-head
  values={'ipsr':31 if ctx==1 else 0,'control':3 if ctx==8 else 2 if ctx==4 else 0,'msplim':limit if ctx!=4 else sp-12,'psplim':limit if ctx==4 else sp-16}
  reads=[];writes=[];minsp=[S.LAYOUT.stack]
  def code(u,a,z,d):
   minsp[0]=min(minsp[0],m.reg('sp'))
   if a in special:
    reg,kind=special[a];reads.append(kind)
    m.setreg(reg,values[kind]);m.uc.reg_write(UC_ARM_REG_PC,(a+4)|1)
  m.uc.hook_add(UC_HOOK_CODE,code)
  m.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append((p,z)))
  mmio=[]
  m.uc.hook_add(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:mmio.append(p) if 0x40000000<=p<0x60000000 else None)
  m.ends.add(ENTRY+4);m.run(ENTRY)
  assert m.reg('sp')==sp==minsp[0] and all(m.reg('r'+str(k))==v for k,v in enumerate(regs)),(ctx,head,reads)
  assert m.uc.reg_read(UC_ARM_REG_APSR)&0xf0000000==0xa0000000 and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
  assert not mmio and all(D<=p and p+z<=D+72 or sp<=p and p+z<=S.LAYOUT.stack for p,z in writes),writes
  sampled=bool(tagged and budget==16 and ctx!=8)
  good=bool(sampled and head is not None and 0<=head<=65535 and head%4==0)
  assert m.u32(D+36)==budget-int(bool(tagged and budget and ctx!=8)) and m.u32(D)==int(sampled) and m.u32(D+4)==int(good) and m.u32(D+24)==int(sampled and not good)
  assert m.u32(D+52)==0 and m.u32(D+44)==(ctx if good else 0)
  if good:
   if ctx==4:assert m.u32(D+12)==head==m.u32(D+32) and m.u32(D+20)==1
   else:assert m.u32(D+8)==head==m.u32(D+28) and m.u32(D+16)==1
   assert m.u32(D+40)==head
  if sampled:
   prefix=['ipsr'] if ctx==1 else ['ipsr','control']; assert reads==prefix+(['ipsr','msplim'] if ctx==1 else ['ipsr','control','msplim' if ctx==2 else 'psplim']),reads
  else:assert reads==((['ipsr'] if ctx==1 else ['ipsr','control']) if tagged and budget else [])
  n+=1;valid+=int(good);invalid+=int(sampled and not good)
print(json.dumps(dict(model_only=True,physical_tested=False,injected_core_register_values=True,cases=n,accepted=valid,invalid=invalid,no_extra_stack=True,no_peripheral_access=True,registers_flags_mask_preserved=True,special_instructions={hex(k):v for k,v in special.items()}),indent=2))


