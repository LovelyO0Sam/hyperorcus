"""ATK 1.1.9 synthetic compare setup + RX validation; no physical peripheral or USB."""
from atk import *
import json,itertools,re,hashlib
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_MODE_MCLASS,UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_PC
src=Path('D:/atk/PHANTOM-DECOMPILE/V1.1.9')
assert hashlib.sha256(raw).hexdigest()=='767f97731f63edeb60ddcd3a77390d229c5fae08d1ed3d1f14630be659f776f0'
names=['191a0','17abc','1917c','17cd0','17d28','18ff0','193e0','17d50']
checks={};current=None
for line in (src/'all_assembly.asm').read_text('utf8').splitlines():
 if line.startswith('; ====='):
  current=next((n for n in names if 'FUN_000'+n+' ' in line),None)
 elif current and line.startswith('0x'):
  a,data,*_=line.split();off=int(a,16)-base;data=bytes.fromhex(data)
  assert raw[off:off+len(data)]==data
  checks[current]=checks.get(current,0)+1
assert set(checks)==set(names)
for n in names:assert 'FUN_000'+n in next((src/'functions').glob('000'+n+'_*.c')).read_text('utf8')
dev=0x20021000;ctx=dev+0x100;spi=0x5004d000;timer=0x500cb000
def fixture(native_stop=False):
 m=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
 for a,n in [(0x10000,0x70000),(0x20000000,0x40000),(0x50000000,0x100000),(0xffc000,4096),(0xe000e000,4096)]:m.mem_map(a,n)
 m.mem_write(base+0xc00,raw[0xc00:])
 def put(a,v):m.mem_write(a,struct.pack('<I',v))
 def get(a):return struct.unpack('<I',m.mem_read(a,4))[0]
 put(0x200289e8,dev);put(dev+16,ctx);put(ctx,spi);put(0x2000fffc,timer)
 m.mem_write(0x2002a143,b'\1')
 stubs=[]
 def hook(m,pc,n,_):
  if pc==0x1c3bc:
   desc=m.reg_read(UC_ARM_REG_R2)
   assert get(desc)==0x2001032c and get(desc+4)==2
  stubs.append(pc)
  m.reg_write(UC_ARM_REG_R0,0);m.reg_write(UC_ARM_REG_PC,m.reg_read(UC_ARM_REG_LR))
 for a in (0x17a94,0x1c584,0x1c3bc,0x1ce80,0x1c4fc,0x17d50):
  if a==0x17d50 and native_stop:continue
  m.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
 def call(pc,arg=0x20029b58):
  m.reg_write(UC_ARM_REG_R0,dev);m.reg_write(UC_ARM_REG_R1,arg)
  m.reg_write(UC_ARM_REG_SP,0x2003ff00);m.reg_write(UC_ARM_REG_LR,0x78001)
  m.emu_start(pc|1,0x78000,count=15000)
  assert m.reg_read(UC_ARM_REG_PC)==0x78000
  return struct.unpack('<i',struct.pack('<I',m.reg_read(UC_ARM_REG_R0)))[0]
 return m,put,get,call,stubs
rows=[]
for delay in (11,12,16,32,125,8000,8001):
 m,put,get,call,stubs=fixture();put(0x2000fff8,delay)
 rc=call(0x191a0)
 cc=[get(timer+0x540+j*4) for j in range(6)]
 assert 0x1c3bc in stubs and cc[:3]==[32,96,156],(stubs,cc)
 if 12<=delay<=8000:assert rc==0 and cc[3:]==[16*delay+k for k in (36,16,96)]
 else:assert rc==-22
 rows.append(dict(delay=delay,rc=rc,cc=cc))
out={}
for start,sc,end,ec,tx,rx in itertools.product((0,1),repeat=6):
 m,put,get,call,stubs=fixture()
 m.mem_write(0x2002a15e,b'\1\1\1');put(spi+0x100,start);put(spi+0x108,end)
 put(timer+0x540,sc);put(timer+0x544,ec);put(spi+0x744,8+tx);put(spi+0x70c,8+rx)
 data=bytes.fromhex('a0b70100ffff6821');m.mem_write(0x20029655,data)
 rc=call(0x18ff0)
 expected=(0 if tx and rx else -5) if end or ec else (-116 if start or sc else -62)
 assert rc==expected and (bytes(m.mem_read(0x20029b58,8))==data)==(rc==0),(rc,expected)
 out[rc]=out.get(rc,0)+1
print(checks,rows,out)
Path('atk-phase.json').write_text(json.dumps(dict(verified_instructions=checks,setup=rows,completion=out,teardown_stubbed=True,hardware=False),indent=2))
