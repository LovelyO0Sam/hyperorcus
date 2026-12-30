"""Native instruction replay for W99, no hardware or firmware output."""
import ctypes,json,itertools
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from start_observer import module as f,build,LAB,BASE
from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_APSR
from minimal_build_replay import spi
D=f.D;S=f.S;Arm=f.Arm;e1=f.e1;START=0xe06dcb8
b,im=build();n=good=0
for tagged,ready,transport,cmd,length,ordinal,seq in itertools.product((False,True),(False,True),(0,1),(0x16,0x41),(7,9,3),(62,63),(2,0xffffffff)):
 with Arm(im,layout=S.LAYOUT) as m:
  m.uc.mem_map(e1.GRTC&~4095,4096)
  try:m.uc.mem_map(spi&~4095,4096)
  except Exception:pass
  m.stub(0xe0745bc,1);m.run(b.symbols['init65'],2)
  if not tagged:m.put32(D+48,0)
  m.put32(D+56,seq);m.put32(D+60,0xaabbccdd);m.put32(D+64,0x42);m.put32(D+68,33)
  m.put32(D+28,ordinal);m.put32(D+32,0);m.put32(e1.GRTC,1234);m.put32(e1.GRTC+4,0)
  m.uc.mem_write(e1.TIMER_READY,bytes([ready]));m.uc.mem_write(e1.SENSOR_READY,bytes([ready]));m.uc.mem_write(e1.TRANSPORT,bytes([transport]))
  regs={f'r{k}':k+0x100 for k in range(13)};regs.update(r3=spi,r4=length,r5=1,r6=cmd,r8=0)
  for k,v in regs.items():m.setreg(k,v)
  m.uc.reg_write(UC_ARM_REG_APSR,0xa0000000);m.ends.add(START+6)
  reads=[];writes=[]
  m.uc.hook_add(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.append(p) if 0x40000000<=p<0x60000000 else None)
  m.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append((p,v)) if 0x40000000<=p<0x60000000 else None)
  m.run(START)
  assert all(m.reg(k)==v for k,v in regs.items()) and m.reg('sp')==S.LAYOUT.stack
  assert m.uc.reg_read(UC_ARM_REG_APSR)&0xf0000000==0xa0000000
  assert writes==[(spi+0x108,0),(spi,1)],(writes,spi)
  valid=tagged and ready and not transport and cmd==0x16 and length in (7,9) and ordinal==63
  odd=((seq+1)&0xffffffff)|1
  assert m.u32(D+56)==(((odd+1)&0xffffffff) if valid else odd if tagged else seq)
  assert reads==([e1.GRTC,e1.GRTC+4] if valid else []),reads
  if valid:
   assert m.u32(D+60)==1234 and m.u32(D+64)==0 and m.u32(D+68)==1 and m.u32(D+36)==1
  else:assert m.u32(D+36)==0 and m.u32(D+60)==0xaabbccdd
  n+=1;good+=int(valid)
print('PASS native START saved registers, APSR, exact original peripheral writes',n,'eligible',good,flush=True)
# Reuse the existing W70 phase mailbox tests and original SPI callback audit, not a device.
ns=dict(f.__dict__)
src=(BASE/'phase_checks.py').read_text(encoding='utf-8-sig').replace('from firmware import *','')
ns['__name__']='phase_checks99';exec(compile(src,'phase_checks99','exec'),ns)
p,v=ns['run_phase'](b,im);print('PASS mailbox phase',p,v,flush=True)
ns=dict(f.__dict__)
src=(BASE/'actual_callback_audit.py').read_text(encoding='utf-8-sig').replace('from firmware import *','')
ns['__name__']='callback99';exec(compile(src,'callback99','exec'),ns)
cases=[]
for w,length,status,seed,sampled in itertools.product((0,1),(6,8),(0,1,0x80,0xff),(0,127),(0,1)):
 a=ns['run'](b,b.image,False,w,length,status,seed,False)
 z=ns['run'](b,im,True,w,length,status,seed,sampled)
 assert a['samples']==z['samples'] and a['sample_state']==z['sample_state'],(w,length,status,seed,sampled,a,z)
 cases.append(dict(wireless=w,length=length,status=status,seed=seed,sampled=sampled,stock_stack=a['depth'],candidate_stack=z['depth']))
print('PASS genuine native callback equivalence',len(cases),flush=True)
print(json.dumps(dict(model_only=True,physical_tested=False,flashable=False,start_cases=n,eligible=good,phase_cases=p,phase_accepted=v,callback_cases=len(cases),max_stock_stack=max(x['stock_stack'] for x in cases),max_candidate_stack=max(x['candidate_stack'] for x in cases),peripheral_writes_unchanged=True),indent=2))
