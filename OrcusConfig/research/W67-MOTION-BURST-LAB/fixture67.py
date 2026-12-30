from firmware import *
from checks65 import verify
def fixture(b,im):
 with Arm(im,layout=S.LAYOUT) as m:
  m.stub(0xe0745bc,1);m.run(b.symbols['init65'],2)
  for p in (e1.SENSOR_READY,e1.TIMER_READY):m.uc.mem_write(p,b'\1')
  vals=(64,1,8*65537,1,0,100,0,32,32,1,0x23006117,37)
  m.uc.mem_write(D,struct.pack('<12I',*vals))
  q=bytearray(packet());q[12]+=1;m.uc.mem_write(M.PACKET,bytes(q));m.run(M.GROUP1)
  out=bytes(m.uc.mem_read(M.PACKET,64))
  assert out[:8]==bytes.fromhex('a000003a01960067') and struct.unpack_from('<12I',out,16)==vals
  return out
if __name__=='__main__':
 b,im=build();(LAB/'stats.bin').write_bytes(fixture(b,im))
