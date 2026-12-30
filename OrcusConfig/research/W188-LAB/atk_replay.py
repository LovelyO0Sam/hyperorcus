"""Replay only the ATK sensor transfer handoff with synthetic state. No device access."""
from atk import *
import itertools,json,hashlib
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_MODE_MCLASS,UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
from unicorn.arm_const import UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_R0,UC_ARM_REG_PC
sha=hashlib.sha256(raw).hexdigest()
assert sha=='767f97731f63edeb60ddcd3a77390d229c5fae08d1ed3d1f14630be659f776f0'
delta=0x20010320-0x60e70
anchors=[a for a in range(0x60c00,0x61000,4) if u(a)==a+delta]
assert len(anchors)>=5 and raw[0x60e70:0x60e79]==b'\x16'+b'\xff'*8
assert u(0x80bc)==0x60e70+delta and u(0x809c)==0x60e7c+delta+4
assert raw[0x60e7c:0x60e80]==bytes.fromhex('c041c040')
def run(end,count,ptr,t1,t2,t3):
 m=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
 m.mem_map(0x10000,0x70000);m.mem_write(base+0xc00,raw[0xc00:])
 m.mem_map(0xffc000,4096) # synthetic device variant registers
 m.mem_map(0x20000000,0x40000);m.mem_map(0x50000000,0x100000)
 def wr(p,v):m.mem_write(p,struct.pack('<I',v))
 def rd(p):return struct.unpack('<I',m.mem_read(p,4))[0]
 timer=u(0x8098);dev=0x20021000;ctx=0x20021100;spi=0x5004d000
 wr(u(0x8088),1);wr(u(0x8090),dev);wr(dev+16,ctx);wr(ctx,spi);wr(u(0x8094),32)
 wr(spi+0x108,end);wr(spi+0x744,count);wr(spi+0x73c,ptr)
 wr(u(0x80c0),0x1234)
 seq=iter([t1,t2,t3])
 def timer_read(uc,access,a,size,val,data):wr(a,next(seq))
 m.hook_add(UC_HOOK_MEM_READ,timer_read,begin=timer+0x540,end=timer+0x540)
 stop=0x78000
 m.reg_write(UC_ARM_REG_R0,dev);m.reg_write(UC_ARM_REG_SP,0x2003ff00);m.reg_write(UC_ARM_REG_LR,stop|1)
 m.emu_start((base+0x7f3c)|1,stop,count=240)
 assert m.reg_read(UC_ARM_REG_PC)==stop
 result=m.reg_read(UC_ARM_REG_R0);rc=result-(1<<32) if result>>31 else result
 configured=rd(spi+0x740)==9
 if configured:
  assert rd(spi+0x73c)==0x20010320 and rd(spi+0x708)==9 and rd(spi+0x704)==0x20029654
 assert rd(timer+0x1d0)==(0x1234 if rc==0 else 0)
 return rc,configured
rows=[]
for e,n,p,t1,t2,t3 in itertools.product((0,1),(1,2,3),(0x2001032c,0x20010330),(495,496),(495,496),(495,496)):
 rc,configured=run(e,n,p,t1,t2,t3)
 good=e==1 and n==2 and p==0x20010330
 assert rc==(-5 if not good else -62 if max(t1,t2,t3)>=496 else 0),(rc,e,n,p,t1,t2,t3)
 assert configured==(good and t1<496)
 rows.append([e,n,hex(p),t1,t2,rc,configured])
Path('atk-transfer.json').write_text(json.dumps(dict(sha256=sha,entry_file='0x7f3c',ram_mapping_hypothesis=hex(delta),self_pointer_offsets=list(map(hex,anchors)),synthetic_period=32,columns=['end','amount','pointer','capture1','capture2','capture3','rc','nine_byte_setup'],rows=rows,physical=False),indent=2))
print('PASS',len(rows))


