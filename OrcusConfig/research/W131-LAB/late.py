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
  m.stub(motion.NATIVE_CALLBACK,effect=lambda c:cb.append(worker.callback(c)[0]) or 0)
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
     assert failed==[0,1]*(miss//2),failed
    payload=bytes([0xa8,0xb7,i+1,0,255-i,255])
    m.uc.mem_write(rx,b'\0'+payload);m.put32(spi+0x108,1);m.run(0xe06d7a0)
    assert m.byte(0x2300e1f1)==0
    m.run(0xe06d7a0)
   depth=m.u32(q.Q+32);assert depth==((burst-1)%8)+1
   for j in range(depth):m.run(q.THREAD)
   assert cb==[q.decode(payload)]*depth
   out.append((mode,rate,miss,burst,depth,len(failed),cb[0].hex()))
 return out
if __name__=='__main__':
 assert __debug__
 old=chain(im);new=chain(fw.build()[1]);assert old==new
 print(json.dumps(dict(offline=True,late_end_only=sum(r[3]==1 for r in old),duplicate_if_worker_delayed=sum(r[4]>1 for r in old),purge_on_ninth=sum(r[3]==9 for r in old),cases=len(old),callbacks_and_hardware_stubbed=True,example=old[10]),indent=2))
