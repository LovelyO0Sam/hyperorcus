from stall import *
from route_probe import MAGIC,BUS
def run():
 b,im=build(); count=0
 with fixture(im) as (m,out,fail,writes):
  m.uc.mem_write(e1.TRANSPORT,b'\0');m.uc.mem_write(e1.TIMER_READY,b'\1');m.uc.mem_write(e1.SENSOR_READY,b'\1')
  cmd=packet(page=MAGIC-0x7f4a)
  def get(data=cmd):
   m.uc.mem_write(M.PACKET,data);m.run(M.GROUP1)
   assert not writes and m.reg('sp')==S.LAYOUT.stack
   return bytes(m.uc.mem_read(M.PACKET,64))
  for j in range(64):
   fields=[(0x80000000|(j+k)%8) if j&(1<<(k%6)) else 0 for k in range(9)]
   for k,val in enumerate(fields[:6]):m.put32(M.TIMER+0x1c0+4*k,val)
   for off,val in zip((0x80,0x8c,0x90),fields[6:]):m.put32(spi+off,val)
   m.put32(M.TIMER+0x304,0x10000);m.uc.mem_write(AGE,bytes([j]))
   assert get()==bytes([160,0,0,58])+cmd[4:14]+struct.pack('<H12I',0x166,*fields,0x10000,0x106+(j<<16),0)
   bus=packet(page=MAGIC+1-0x7f4a)
   vals=[(j*256+i) for i in range(12)]
   for o,v in zip(BUS,vals):m.put32(spi+o,v)
   assert get(bus)==bytes([160,0,0,58])+bus[4:14]+struct.pack('<H12I',0x166,*vals)
   count+=1
  for a,val in [(e1.TIMER_READY,0),(e1.SENSOR_READY,0),(e1.TRANSPORT,1),(0x2300bb80,0),(0x23006d04,0),(spi+0x500,0)]:
   old=bytes(m.uc.mem_read(a,4));m.put32(a,val);assert get()[0]==163;m.uc.mem_write(a,old)
  for off in (2,3,8):
   x=bytearray(cmd)
   if off==8:x[8:12]=bytes(4)
   else:x[off]^=1
   assert get(bytes(x))[0]==163
 return dict(reads=count,bus_reads=count,denied=9,peripheral_writes=len(writes),device=False)
if __name__=='__main__':
 r=run();print(r);(LAB/'telemetry.json').write_text(json.dumps(r,indent=2))
