from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
import sys
sys.path.insert(0,str((ROOT/'bin/source')))
from superlamzu.hexfile import Image
from superlamzu.emulation import Arm,MemoryLayout
from unicorn import UC_HOOK_CODE
from hashlib import sha256
f=next((ROOT/'bin/source/firmware/ORCUS/receiver').glob('*Dongle*capurad*')); im=Image(f)
L=MemoryLayout(ram_regions=((0x23000000,0x40000),), stack=0x23030000,stop=0x2303f000,copies=((0xe0c3abc,0x230017a0,0x2240),(0xe0c5cfc,0x230039e0,0x2080)))
Q=0x23006b18+1280; BUSY=0x23007a7c; SRC=0x23008b52; worker=0x23001a0c; stop=0x23001a3e; done=0x23001838; packet=bytes([0,0,3,0,0,0,0,0])
def one(when):
 with Arm(im,layout=L) as c:
  offers=[]
  def endp(z):offers.append(bytes(z.uc.mem_read(z.reg('r2'),8)));return 0
  c.stub(0x230039a0,effect=endp)
  c.uc.mem_write(Q,bytes([0,0,1,0,25,25])+bytes(634)); c.uc.mem_write(Q+12,bytes([16,0,3,0])+packet+bytes(4)); c.put32(BUSY,0); c.setreg('r6',SRC)
  c.ends.add(stop);c.run(worker)
  assert offers==[packet] and c.u32(BUSY)==1
  cp0=(c.byte(Q+3),c.byte(Q+1))
  if when=='before':c.run(done)
  c.ends.add(0x23001a14);c.setreg('r6',SRC);c.run(worker); assert c.reg('pc')==0x23001a14
  ctx=c.uc.context_save()
  if when=='between':
   c.setreg('sp',0x23028000);c.setreg('lr',L.stop|1);c.uc.emu_start(done|1,L.stop,count=500);assert c.reg('pc')==L.stop;c.uc.context_restore(ctx)
  c.ends.remove(0x23001a14);c.uc.emu_start(0x23001a15,L.stop,count=500)
  assert c.reg('pc')==stop
  return cp0,(c.byte(Q+3),c.byte(Q+1)),c.u32(BUSY),[x.hex() for x in offers]
print(sha256(f.read_bytes()).hexdigest());print({t:one(t) for t in ('before','between','none')})
