from checks64 import *
import random
from hashlib import sha256
sys.path.append(str(LAB.parent/'W105-LAB'))
from calibration import trial
from chain import chain
from cs import wave
def main():
 if not __debug__:raise RuntimeError()
 b,image=build()
 report,mock=verify(b,image)
 (LAB/'mock.bin').write_bytes(mock)
 addresses=[0x5f922504,0x5f9b1504,0x5f9b21c8,0x5f934094,0x5f934524,0x5f934528,0x5f93452c]
 state={0x230074d0:31,0x230074d4:2147483647,0x230074dc:9,0x230074e4:251,0x2300ddd8:0xe089dd4,0x2300dddc:0xe089da4,0x2300dde0:0xffff02,0x2300db5e:0xa000,0x2300dbb8:0x420048}
 rng=random.Random(107)
 with Arm(image,layout=S.LAYOUT) as m:
  for base in {p&~4095 for p in addresses+[e1.GPIO,e1.GRTC]}:m.uc.mem_map(base,4096)
  reads=[];writes=[];revoke=0;dt=1;idx=0;pattern=None
  def read(u,a,p,z,v,d):
   nonlocal idx
   if p==addresses[2] and revoke:u.mem_write(revoke,bytes([int(revoke==e1.TRANSPORT)]))
   if p==e1.GPIO+12:
    m.put32(p,(idx%2)<<8);idx+=1
    t=(m.u32(e1.GRTC)+(m.u32(e1.GRTC+4)<<32)+(pattern[(idx-1)%12] if pattern is not None else dt))%(1<<52)
    m.put32(e1.GRTC,t&0xffffffff);m.put32(e1.GRTC+4,t>>32)
   if 0x40000000<=p<0x60000000:reads.append((p,z))
  m.add_hook(UC_HOOK_MEM_READ,read)
  m.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append((p,z)))
  def query(q,mask=0):
   nonlocal idx
   idx=0
   for p,v in zip((e1.TRANSPORT,e1.SENSOR_READY,e1.TIMER_READY),(0,1,1)):m.uc.mem_write(p,bytes([v]))
   m.uc.mem_write(M.PACKET,q);m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
   for k in range(13):m.setreg('r'+str(k),0x123400+k)
   reads.clear();writes.clear();m.run(M.GROUP1)
   assert m.reg('sp')==S.LAYOUT.stack and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
   assert all(m.reg('r'+str(k))==0x123400+k for k in range(13))
   assert all(M.PACKET<=p and p+z<=M.PACKET+64 or S.LAYOUT.stack-40<=p and p+z<=S.LAYOUT.stack for p,z in writes)
   return bytes(m.uc.mem_read(M.PACKET,64))
  for p,v in state.items():m.put32(p,v)
  for i in range(256):
   vals=[rng.getrandbits(32) for _ in addresses]
   for p,v in zip(addresses,vals):m.put32(p,v)
   m.uc.mem_write(0x2300f377,bytes([i,i%2]))
   q=packet(rng.getrandbits(32),1);r=query(q,i&1)
   assert r==bytes([160,0,0,58])+q[4:14]+struct.pack('<H12I',SCHEMA,*vals,0xe089dd4,0xe089da4,0xffff02,0xa000,i+256*(i%2))
   assert reads==[(p,4) for p in addresses]
  (LAB/'detail.bin').write_bytes(r)
  for p,v in state.items():
   m.put32(p,0);assert query(packet(page=1))[0]==163 and not reads;m.put32(p,v)
  for revoke in (e1.SENSOR_READY,e1.TIMER_READY,e1.TRANSPORT,0x230074d0):
   assert query(packet(page=1))[0]==163
  revoke=0;m.put32(0x230074d0,31)
  for i in range(3,256):
   assert query(packet(page=i))[0]==163 and not reads
  for base,dt in product([0,2**27-1,2**32-1,2**52-1],[0,1,8,9,-1,2**32+1]):
   m.put32(e1.GRTC,base&0xffffffff);m.put32(e1.GRTC+4,base>>32)
   r=query(packet(page=2))
   assert r[0]==160 and reads==[(p,4) for p in (e1.GRTC,e1.GRTC+4,e1.GPIO+12,e1.GRTC,e1.GRTC+4)]*12
   want=tuple((((base+i*dt)<<5)&0xffffffff)+dt*2+i%2 if 0<=dt<=8 else (30 if dt==9 else 62) for i in range(12))
   assert struct.unpack('<12I',r[16:])==want,(base,dt,struct.unpack('<12I',r[16:]),want)
   (LAB/'samples.bin').write_bytes(r)
  mixed=0
  for badpos in range(12):
   for bad in (9,-1,2**32+1):
    pattern=[2]*12;pattern[badpos]=bad
    m.put32(e1.GRTC,0xfffffff0);m.put32(e1.GRTC+4,0xfffff)
    r=query(packet(page=2));assert r[0]==160
    want=[];t=(1<<52)-16
    for i,d in enumerate(pattern):
     want.append((((t<<5)&0xffffffff)+d*2+i%2) if 0<=d<=8 else (30 if d==9 else 62));t=(t+d)%(1<<52)
    assert struct.unpack('<12I',r[16:])==tuple(want)
    assert len(reads)==60
    mixed+=1
  pattern=None
  for f in (1<<30,1<<31):
   m.put32(e1.GRTC+4,f);assert query(packet(page=2))[0]==163
  for cmd in (0x16,0x96):
   with Arm(b.image,layout=S.LAYOUT) as old:
    q=bytearray(packet(page=1));q[5]=cmd;old.uc.mem_write(M.PACKET,bytes(q));old.run(M.GROUP1)
    assert old.byte(M.PACKET)==163
   if cmd==0x16:
    m.uc.mem_write(M.PACKET,bytes(q));m.run(M.GROUP1);assert m.byte(M.PACKET)==163
 for i in [*range(1,46),47]:assert trial(image,i)==trial(b.image,i)
 for r,v in [(108,None),(2,None),(21,None),(34,1),(34,0),(64,65),(64,64)]:assert wave(image,r,v)==wave(b.image,r,v)
 cases=0
 for args in product([0,32,160,128],[183,191,0,255],[1,24,45,47,(47,24,47),(47,47,45)]):
  assert chain(image,*args)==chain(b.image,*args);cases+=1
 report.update(detail_valid=256,detail_invalid_page=253,revoked=4,detail_mmio_reads=7,guard_failures=9,window_cases=26,mixed_window_cases=mixed,stack=40,calibration=46,cs=7,recovery=cases,hardware_tested=False)
 print(json.dumps(report,indent=2))
if __name__=='__main__':main()

