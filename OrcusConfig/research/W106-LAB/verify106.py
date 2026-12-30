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
 addresses=[*range(0x2300ddd8,0x2300dde4,4),*range(0x2300dbac,0x2300dbbc,4),*range(0x23006c30,0x23006c40,4),0x2300f377,0x2300f378]
 rng=random.Random(106)
 with Arm(image,layout=S.LAYOUT) as m:
  reads=[];writes=[];revoke=0
  def read(u,a,p,z,v,d):
   reads.append((p,z))
   if revoke and p==addresses[3]:u.mem_write(revoke,bytes([int(revoke==e1.TRANSPORT)]))
  m.add_hook(UC_HOOK_MEM_READ,read)
  m.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append((p,z)))
  def query(q,mask=0):
   for p,v in zip((e1.TRANSPORT,e1.SENSOR_READY,e1.TIMER_READY),(0,1,1)):m.uc.mem_write(p,bytes([v]))
   m.uc.mem_write(M.PACKET,q);m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
   for k in range(13):m.setreg('r'+str(k),0x123400+k)
   reads.clear();writes.clear();m.run(M.GROUP1)
   assert m.reg('sp')==S.LAYOUT.stack and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
   assert all(m.reg('r'+str(k))==0x123400+k for k in range(13))
   assert all(M.PACKET<=p and p+z<=M.PACKET+64 or S.LAYOUT.stack-40<=p and p+z<=S.LAYOUT.stack for p,z in writes)
   assert not any(0x40000000<=p<0x60000000 for p,z in reads)
   return bytes(m.uc.mem_read(M.PACKET,64))
  for i in range(256):
   raw=rng.randbytes(45)+bytes([i])
   for j,p in enumerate(addresses):m.uc.mem_write(p,raw[j*4:j*4+4] if j<11 else raw[44+j-11:45+j-11])
   q=packet(rng.getrandbits(32),1)
   r=query(q,i&1)
   assert r==bytes([160,0,0,58])+q[4:14]+struct.pack('<H',SCHEMA)+raw+bytes(2)
   assert [(p,z) for p,z in reads if p in addresses]==[(p,4 if j<11 else 1) for j,p in enumerate(addresses)]
  (LAB/'detail.bin').write_bytes(r)
  for revoke in (e1.SENSOR_READY,e1.TIMER_READY,e1.TRANSPORT):assert query(packet(page=1))[0]==163
  revoke=0
  for i in range(2,256):
   assert query(packet(page=i))[0]==163 and not any(p in addresses for p,z in reads)
  for cmd in (0x16,0x96):
   with Arm(b.image,layout=S.LAYOUT) as old:
    q=bytearray(packet(page=1));q[5]=cmd;old.uc.mem_write(M.PACKET,bytes(q));old.run(M.GROUP1)
    assert old.byte(M.PACKET)==163
   if cmd==0x16:
    m.uc.mem_write(M.PACKET,bytes(q));m.run(M.GROUP1);assert m.byte(M.PACKET)==163
 for i in range(1,48):assert trial(image,i)==trial(b.image,i)
 for r,v in [(108,None),(2,None),(21,None),(34,1),(34,0),(64,65),(64,64)]:assert wave(image,r,v)==wave(b.image,r,v)
 cases=0
 for args in product([0,32,160,128],[183,191,0,255],[1,24,45,46,47,(46,24,47),(47,46,45)]):
  assert chain(image,*args)==chain(b.image,*args);cases+=1
 report.update(detail_valid=256,detail_invalid_page=254,revoked=3,detail_mmio_reads=0,stack=40,calibration=47,cs=7,recovery=cases,hardware_tested=False)
 print(json.dumps(report,indent=2))
if __name__=='__main__':main()

