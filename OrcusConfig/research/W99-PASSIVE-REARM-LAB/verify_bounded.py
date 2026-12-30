"""W99 bounded passive ABI and normal START lifecycle replay. No devices."""
import ctypes,json,itertools
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from bounded_observer import module as f,build,packet
from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_PRIMASK,UC_ARM_REG_APSR
from minimal_build_replay import spi
D=f.D;S=f.S;Arm=f.Arm;e1=f.e1;START=0xe06dcb8
b,im=build()
def setup(m):
 m.stub(0xe0745bc,1);m.run(b.symbols['init65'],2)
 for p in (e1.SENSOR_READY,e1.TIMER_READY):m.uc.mem_write(p,b'\1')
 m.uc.mem_write(e1.TRANSPORT,b'\0');m.uc.mem_write(0x2300e1f1,b'\0')
def rpc(m,q,mask=0):
 m.uc.mem_write(f.M.PACKET,bytes(q));m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
 for k in range(13):m.setreg('r'+str(k),0x400+k)
 writes=[];reads=[]
 h=m.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append((p,z)))
 j=m.uc.hook_add(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.append(p))
 m.run(f.M.GROUP1);m.uc.hook_del(h);m.uc.hook_del(j)
 assert m.reg('sp')==S.LAYOUT.stack and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
 assert all(m.reg('r'+str(k))==0x400+k for k in range(13))
 assert not any(0x40000000<=p<0x60000000 for p in reads)
 # Native stats helper has a nested stack save of 20 bytes.
 assert all(f.M.PACKET<=p and p+z<=f.M.PACKET+64 or D<=p and p+z<=D+72 or S.LAYOUT.stack-80<=p and p+z<=S.LAYOUT.stack for p,z in writes),writes
 return bytes(m.uc.mem_read(f.M.PACKET,64))
def good(p):return p[0]==0xa0 and p[3]==58 and int.from_bytes(p[14:16],'little')==f.SCHEMA
bad=0;valid=0
for case in ('profile','type','length','reserved','nonce','magic','get_as_arm','arm_as_get','action3','tag','writer','busy','wireless','sensor','timer','duplicate'):
 for mask in (0,1):
  with Arm(im,layout=S.LAYOUT) as m:
   setup(m);q=bytearray(packet(0x16,1))
   if case=='profile':q[6]=1
   elif case=='type':q[4]=2
   elif case=='length':q[3]=7
   elif case=='reserved':q[2]=1
   elif case=='nonce':q[8:12]=bytes(4)
   elif case=='magic':q[12:14]=bytes(2)
   elif case=='get_as_arm':q[5]=0x96
   elif case=='arm_as_get':q=bytearray(packet(0x16,0))
   elif case=='action3':q=bytearray(packet(0x16,3))
   elif case=='tag':m.put32(D+48,0)
   elif case=='writer':m.put32(D+52,1)
   elif case=='busy':m.uc.mem_write(0x2300e1f1,b'\1')
   elif case=='wireless':m.uc.mem_write(e1.TRANSPORT,b'\1')
   elif case=='sensor':m.uc.mem_write(e1.SENSOR_READY,b'\0')
   elif case=='timer':m.uc.mem_write(e1.TIMER_READY,b'\0')
   elif case=='duplicate':assert good(rpc(m,packet(0x16,1),mask))
   before=bytes(m.uc.mem_read(D,72));p=rpc(m,q,mask)
   assert p[0]==0xa3 and bytes(m.uc.mem_read(D,72))==before,(case,p[0],mask)
   bad+=1
for mask in (0,1):
 with Arm(im,layout=S.LAYOUT) as m:
  setup(m);assert m.u32(D+36)==0 and good(rpc(m,packet(),mask))
  p=rpc(m,packet(0x16,1),mask);assert good(p) and m.u32(D+36)==16384
  m.put32(D+28,63)
  m.uc.mem_map(e1.GRTC&~4095,4096)
  try:m.uc.mem_map(spi&~4095,4096)
  except Exception:pass
  m.put32(e1.GRTC,1234);m.put32(e1.GRTC+4,0)
  def launch(cmd=0x16):
   regs={f'r{k}':k+0x100 for k in range(13)};regs.update(r3=spi,r4=7,r5=1,r6=cmd,r8=0)
   for k,v in regs.items():m.setreg(k,v)
   m.uc.reg_write(UC_ARM_REG_APSR,0xa0000000);m.ends.add(START+6)
   reads=[];writes=[]
   h=m.uc.hook_add(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.append(p) if 0x40000000<=p<0x60000000 else None)
   j=m.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append((p,v)) if 0x40000000<=p<0x60000000 else None)
   m.run(START);m.uc.hook_del(h);m.uc.hook_del(j)
   assert writes==[(spi+0x108,0),(spi,1)] and all(m.reg(k)==v for k,v in regs.items())
   assert m.uc.reg_read(UC_ARM_REG_APSR)&0xf0000000==0xa0000000
   return reads
  assert launch()==[e1.GRTC,e1.GRTC+4] and m.u32(D+36)==16383 and m.u32(D+56)==2
  assert launch(0x42)==[] and m.u32(D+36)==16382 and m.u32(D+56)&1
  # Model end of budget; one opportunity left, then disabled; no further observer RAM modifications.
  m.put32(D+36,1);launch();assert m.u32(D+36)==0
  before=bytes(m.uc.mem_read(D,72));assert launch()==[] and bytes(m.uc.mem_read(D,72))==before
  assert good(rpc(m,packet(0x16,1),mask)) and m.u32(D+36)==16384
  # Stop must work even when transport is changed or sensor/rate readiness disappears.
  m.uc.mem_write(e1.TRANSPORT,b'\1');m.uc.mem_write(e1.SENSOR_READY,b'\0')
  assert good(rpc(m,packet(0x16,2),mask)) and m.u32(D+36)==0 and m.u32(D+56)==0
  before=bytes(m.uc.mem_read(D,72));assert launch()==[] and bytes(m.uc.mem_read(D,72))==before
  valid+=1
print(json.dumps(dict(model_only=True,physical_tested=False,default_off=True,invalid_control_cases=bad,lifecycle_cases=valid,max_start_opportunities=16384,no_control_mmio=True,stop_wired_transition=True),indent=2))

