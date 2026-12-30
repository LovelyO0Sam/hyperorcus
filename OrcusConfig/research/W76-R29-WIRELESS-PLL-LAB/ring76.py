from firmware import *
from itertools import product
def ring(b,im):
 dst=0x23021000;length=dst+256
 counts=[0,0]
 with Arm(im,layout=S.LAYOUT) as m:
  for idx,n in product(range(8),range(26)):
   m.run(b.symbols['init65'],2)
   base=M.QUEUE2
   assert m.byte(base+4)==8 and m.byte(base+5)==12 and m.u32(D+48)==TAG
   m.uc.mem_write(base+2,bytes([idx,idx]))
   m.uc.mem_write(dst,bytes(range(32)))
   m.uc.mem_write(D,b'\xad'*124)
   success=m.run(0x23004c54,2,dst,n)
   assert success==int(1<=n<=12)
   if success:assert bytes(m.uc.mem_read(base+10+12*idx,n))==bytes(range(n))
   assert bytes(m.uc.mem_read(D,124))==b'\xad'*124
   counts[0]+=1
   m.uc.mem_write(base,bytes([0,0,(idx+1)%8,idx,8,12]));m.put32(base+6,base+10)
   m.uc.mem_write(base+10+12*idx,bytes([n])+bytes(range(11)))
   m.uc.mem_write(dst,b'\xa5'*256);m.uc.mem_write(length,b'\x5a')
   result=m.run(0x23004d1c,2,dst,length)
   assert result==int(n<=11) and m.byte(length)==(n if result else 90)
   assert bytes(m.uc.mem_read(dst,256))==(bytes(range(n))+b'\xa5'*(256-n) if result else b'\xa5'*256)
   assert bytes(m.uc.mem_read(D,124))==b'\xad'*124
   counts[1]+=1
 return counts
if __name__=='__main__':print(ring(*build()))

