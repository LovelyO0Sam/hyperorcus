from test134 import cb as sample
from verify import *
from phase_spi_tx_init_candidate import setup,spi,tx,rx
from ORCUS import motion
q=worker.q
def chain(image):
 out=[]
 with Arm(image,layout=S.LAYOUT) as m:
  setup(m,init=True)
  for p in (0xe075858,0xe075398,0xe07d750,0xe07eeb4):m.stub(p,value=0)
  conf=0x23022100;m.put32(0x2300d390,conf);m.put32(conf+0x47,0xe07eee1)
  cb=[];failed=[]
  m.stub(motion.NATIVE_CALLBACK,effect=lambda c:cb.append(sample(c)) or 0)
  for i in range(2):
   m.stub(0x23022500+4*i,effect=lambda c,j=i:failed.append(j) or 0)
  for mode,rate,miss,burst in itertools.product((0,1),(1,2,4,8),(0,1,2,3,8,17),(1,2,8,9)):
   worker.configure(m,mode,0,rate);cb.clear();failed.clear()
   m.uc.mem_write(spi,bytes(4096));assert m.run(0xe06d820)==1
   m.uc.mem_write(0x2300f382,b'\1');m.uc.mem_write(0x2300f375,b'\0')
   m.uc.mem_write(0x2300f377,b'\xb7\0')
   for p in (0x2300df78,0x2300df80,0x2300df64):m.put32(p,0)
   for i in range(2):m.put32(0x2300df68+i*4,0x23022501+i*4)
   for i in range(burst):
    m.run(0xe07efbc);assert m.byte(0x2300e1f1)==1
    if i==0:
     for _ in range(miss):
      m.put32(spi+0x108,0);m.run(0xe06d7a0);m.run(0xe07efbc)
      assert not cb and m.u32(q.Q+32)==0 and m.byte(0x2300e1f1)==1
     assert failed==[] and m.byte(0x2300f375)==miss,failed
    payload=bytes([0xa8,0xb7,i+1,0,255-i,255])
    m.uc.mem_write(rx,b'\0'+payload);m.put32(spi+0x70c,7);m.put32(spi+0x744,7);m.put32(spi+0x108,1);m.run(0xe06d7a0)
    assert m.byte(0x2300e1f1)==0
    m.run(0xe06d7a0)
   depth=m.u32(q.Q+32);assert depth==min(8,burst)
   for j in range(depth):m.run(q.THREAD)
   assert cb==[q.decode(bytes([0xa8,0xb7,k+1,0,255-k,255])) for k in range(burst-depth,burst)]
   out.append((mode,rate,miss,burst,depth,len(failed),cb[0].hex()))
 return out

