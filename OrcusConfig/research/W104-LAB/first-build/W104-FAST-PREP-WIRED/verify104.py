"""Complete native call equivalence and token rejection in W104.
IPSR and GRTC timing injected in model; no physical measurement.
"""
import ctypes,json,itertools
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from prep104 import module as f,build
from minimal_build_replay import setup,spi,motion
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
from unicorn.arm_const import UC_ARM_REG_PC
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
b,im=build();S=f.S;D=f.D;e1=f.e1;Arm=f.Arm
dec=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);ipsr={}
for name in ('prep_entry104','prep_start104'):
 a=b.symbols[name];n=next(x['bytes'] for x in b.allocations if x['name']==name)
 for i in dec.disasm(im.get(a,n),a):
  if i.mnemonic=='mrs' and 'ipsr' in i.op_str:ipsr[i.address]=(i.op_str.split(', ')[0],name)
assert len(ipsr)==2
MOD=1<<52
def trial(image,patched,n,budget,wireless,busy,age,ctx=31,fault='none',base=1000,flags0=0,flags1=0):
 with Arm(image,layout=S.LAYOUT) as c:
  setup(c,init=True);assert c.run(0xe06d820)==1
  c.uc.mem_write(motion.TRANSPORT,bytes([wireless]));c.uc.mem_write(0x2300e1f1,bytes([busy]))
  if patched:
   c.stub(0xe0745bc,1);c.run(b.symbols['init65'],2);c.put32(D+36,budget)
   for p in (e1.SENSOR_READY,e1.TIMER_READY):c.uc.mem_write(p,b'\1')
  for a in (e1.GPIO,e1.GRTC&~4095):
   try:c.uc.mem_map(a,4096)
   except Exception:pass
  if fault=='early_return':c.stub(0xe080468,value=0)
  if fault=='bad_tag' and patched:c.put32(D+48,0);c.put32(D+56,1)
  c.put32(e1.GRTC,base&0xffffffff);c.put32(e1.GRTC+4,((base>>32)&0xfffff)|flags0)
  before=bytes(c.uc.mem_read(D,72)) if patched else None
  trace=[];stack=[];reads=[]
  c.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:trace.append((p,z,v)) if 0x40000000<=p<0x60000000 else None)
  c.uc.hook_add(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.append(p) if p in (e1.GRTC,e1.GRTC+4) else None)
  def hook(u,a,z,d):
   stack.append(c.reg('sp'))
   if patched and a in ipsr:
    reg,site=ipsr[a]
    c.setreg(reg,ctx+int(fault=='wrong_context' and site=='prep_start104'))
    c.uc.reg_write(UC_ARM_REG_PC,(a+4)|1)
   if patched and a==b.symbols['prep_start104']:
    t=(base+age)%MOD;c.put32(e1.GRTC,t&0xffffffff);c.put32(e1.GRTC+4,((t>>32)&0xfffff)|flags1)
    if fault=='wrong_sp':c.put32(D+68,c.u32(D+68)-32)
    elif fault=='nested_invalidated':c.put32(D+56,0)
  c.uc.hook_add(UC_HOOK_CODE,hook)
  for k in range(13):c.setreg('r'+str(k),0x900+k)
  ret=c.run(0xe06dc34,0x16,n)
  assert c.reg('sp')==S.LAYOUT.stack
  outregs=[c.reg('r'+str(k)) for k in range(13)]
  if patched:
   if fault=='bad_tag':assert bytes(c.uc.mem_read(D,72))==before
   else:
    assert c.u32(D+56)==0 and c.u32(D+52)==0
    assert c.u32(D+36)==(0 if c.u32(D+40) else budget-int(bool(ctx and budget)))
    eligible=bool(ctx and budget and budget%64==0 and not wireless and not busy)
    good=eligible and ret==1 and fault=='none' and 0<=age<=124 and not flags0 and not flags1
    assert c.u32(D)==int(eligible) and (c.u32(D+24)>>16)==int(good),(n,budget,wireless,busy,age,ctx,fault,c.u32(D),c.u32(D+24),reads)
    if good:assert int.from_bytes(c.uc.mem_read(D+20,2),'little')==age
    if fault in ('wrong_context','wrong_sp') and eligible and ret==1:assert c.u32(D+40)==1
  return ret,trace,S.LAYOUT.stack-min(stack),outregs
rows=[]
for n,budget,w,busy,ctx,age in itertools.product((6,8),(0,16383,16384),(0,1),(0,1),(0,31),(0,10,124,125)):
 a=trial(b.image,False,n,budget,w,busy,age,ctx);z=trial(im,True,n,budget,w,busy,age,ctx)
 assert a==z,(n,budget,w,busy,ctx,age,a,z)
 rows.append(a)
for fault in ('early_return','wrong_sp','wrong_context','nested_invalidated','bad_tag'):
 a=trial(b.image,False,6,16384,0,0,10,31,fault);z=trial(im,True,6,16384,0,0,10,31,fault)
 assert a==z,(fault,a,z)
wrap=0
for base,age,f0,f1 in itertools.product((1000,2**32-2,MOD-2),(0,2,124,125,-1),(0,1<<30),(0,1<<31)):
 a=trial(b.image,False,6,16384,0,0,age,31,'none',base,f0,f1)
 z=trial(im,True,6,16384,0,0,age,31,'none',base,f0,f1);assert a==z
 wrap+=1
print(json.dumps(dict(model_only=True,physical_tested=False,injected_context_and_clock=True,native_calls=len(rows),fault_cases=5,wrap_cases=wrap,no_extra_stack=True,maximum_stack=max(x[2] for x in rows),unchanged_mmio_and_all_return_registers=True),indent=2))
