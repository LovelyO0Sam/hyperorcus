from firmware import *
import itertools
for k in ('W113','W114','W130','W131','W118'):sys.path.append(str(LAB.parent/(k+'-LAB')))
import verify113 as w, interleave_audit as ia
from verify113 import q,motion,UC_ARM_REG_BASEPRI,UC_ARM_REG_PRIMASK,UC_HOOK_CODE
def cb(c):
 assert c.reg('r0')==c.reg('sp')+2
 return bytes(c.uc.mem_read(c.reg('r0'),6))
def check(im):
 with Arm(im,layout=S.LAYOUT) as m:
  out=[];m.stub(motion.NATIVE_CALLBACK,effect=lambda c:out.append(cb(c)) or 0)
  for count,(mode,direct,rate,n,pri,mask) in enumerate(itertools.product((0,1),(0,1),(1,2,4,8),(*range(1,10),16,17,65),(0,0x60),(0,1)),1):
   w.configure(m,mode,direct,rate);out.clear()
   m.uc.reg_write(UC_ARM_REG_BASEPRI,pri);m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
   records=[bytes([((i%4)*8&8)|((i%4)//2<<7),0])+struct.pack('<HH',i,65535-i) for i in range(n)]
   for data in records:q.produce(m,data)
   # W223 masks the sample lift byte in dispatch; only MOT and XY reach the callback.
   expected=[bytes([r[0]>>7,0])+r[2:] for r in records[-8:]]
   assert m.u32(q.Q+32)==len(expected)
   for _ in expected:m.run(q.THREAD)
   assert out==expected,(out,expected)
   assert m.u32(q.Q+32)==0 and m.uc.reg_read(UC_ARM_REG_BASEPRI)==pri and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
   assert m.uc.mem_read(q.NEXT,4)==b'\x77'*4
  return count
if __name__=='__main__':
 b,im=build()
 print(check(im))
w.END=0xe07efbe
