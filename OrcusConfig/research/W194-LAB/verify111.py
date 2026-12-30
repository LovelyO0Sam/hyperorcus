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
  for i in range(1,256):
   assert query(packet(page=i))[0]==163 and not reads
 for i in range(1,48):assert trial(image,i)==trial(b.image,i)
 for r,v in [(108,None),(2,None),(21,None),(34,1),(34,0),(64,65),(64,64)]:assert wave(image,r,v)==wave(b.image,r,v)
 cases=0
 for args in product([0,32,160,128],[183,191,0,255],[1,24,45,46,47,(46,24,47),(47,46,45)]):
  assert chain(image,*args)==chain(b.image,*args);cases+=1
 report.update(rejected_pages=255,stack=40,calibration=47,cs=7,recovery=cases,hardware_tested=False)
 print(json.dumps(report,indent=2))
if __name__=='__main__':main()

