"""Nested entry uses real native prologue/exit and invalidates outer anchor.
The nested interrupt stack displacement is modeled, no hardware access."""
import ctypes,json
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from prep104 import module as f,build
from minimal_build_replay import spi
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_PC
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
b,im=build();S=f.S;D=f.D;e1=f.e1;Arm=f.Arm
dec=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);ipsr={}
for name in ('prep_entry104','prep_start104'):
 a=b.symbols[name];n=next(x['bytes'] for x in b.allocations if x['name']==name)
 for i in dec.disasm(im.get(a,n),a):
  if i.mnemonic=='mrs' and 'ipsr' in i.op_str:ipsr[i.address]=i.op_str.split(', ')[0]
with Arm(im,layout=S.LAYOUT) as m:
 m.stub(0xe0745bc,1);m.run(b.symbols['init65'],2);m.put32(D+36,16384)
 for p in (e1.SENSOR_READY,e1.TIMER_READY):m.uc.mem_write(p,b'\1')
 m.uc.mem_write(e1.TRANSPORT,b'\0');m.uc.mem_write(0x2300e1f1,b'\0')
 m.uc.mem_map(e1.GRTC&~4095,4096);m.put32(e1.GRTC,1000);m.put32(e1.GRTC+4,0)
 try:m.uc.mem_map(spi&~4095,4096)
 except Exception:pass
 context=[31]
 def hook(u,a,z,d):
  if a in ipsr:m.setreg(ipsr[a],context[0]);m.uc.reg_write(UC_ARM_REG_PC,(a+4)|1)
 m.uc.hook_add(UC_HOOK_CODE,hook)
 ENTRY=0xe06dc34;EXIT=0xe06dc46;START=0xe06dcb8
 m.ends.add(ENTRY+4);m.run(ENTRY,0x16,6)
 assert m.u32(D+56)==1 and m.u32(D+68)==S.LAYOUT.stack-32 and m.u32(D+44)==31
 outer=m.reg('sp')
 # Model an interrupt preempting the outer call before native START.
 nested=outer-64;context[0]=21;m.setreg('sp',nested);m.setreg('lr',m.stop|1);m.setreg('r0',0x16);m.setreg('r1',6)
 m.uc.emu_start(ENTRY|1,ENTRY+4,count=20000)
 assert m.reg('sp')==nested-32 and m.u32(D+56)==0
 m.uc.emu_start(EXIT|1,m.stop,count=20000)
 assert m.reg('sp')==nested and m.u32(D+56)==0
 # Outer resumes; true hardware START writes are replayed, stale anchor refused.
 context[0]=31;m.setreg('sp',outer);m.setreg('r3',spi);m.setreg('r5',1);m.setreg('r8',0)
 reads=[];writes=[]
 m.uc.hook_add(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.append(p) if 0x40000000<=p<0x60000000 else None)
 m.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append((p,v)) if 0x40000000<=p<0x60000000 else None)
 m.uc.emu_start(START|1,START+6,count=20000)
 assert reads==[] and writes==[(spi+0x108,0),(spi,1)]
 assert m.u32(D+56)==0 and m.u32(D+24)>>16==0
 m.uc.emu_start(EXIT|1,m.stop,count=20000);assert m.reg('sp')==S.LAYOUT.stack
print(json.dumps(dict(model_only=True,physical_tested=False,nested_native_entry_and_exit=True,outer_stale_anchor_rejected=True,extra_stack=0,normal_mmio_replayed=True),indent=2))
