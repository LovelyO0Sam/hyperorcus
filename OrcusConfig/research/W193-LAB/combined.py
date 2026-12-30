import struct
from test134 import cb as sample
from verify import *
from phase_spi_tx_init_candidate import setup,spi,tx,rx
from ORCUS import motion
q=worker.q
import firmware87 as sync
import sys
sys.modules['firmware']=sync
import integration71 as wire
def chain(b,image):
 out=[]
 with wire.setup71(b,image) as m:
  m.uc.mem_unmap(wire.TIMER,4096)
  setup(m,init=True)
  m.put32(wire.TIMER+0x200,1);m.put32(wire.TIMER+0x304,0x10000)
  for p in (0xe075858,0xe075398,0xe07d750,0xe07eeb4):m.stub(p,value=0)
  conf=0x23022100;m.put32(0x2300d390,conf);m.put32(conf+0x47,0xe07eee1)
  cb=[];failed=[]
  m.stub(motion.NATIVE_CALLBACK,effect=lambda c:cb.append(sample(c)) or 0)
  for i in range(2):
   m.stub(0x23022500+4*i,effect=lambda c,j=i:failed.append(j) or 0)
  for mode,rate,miss,burst in itertools.product((0,),(8,),(0,1,2,3,8,17),(1,8,9,64,65)):
   worker.configure(m,mode,0,rate);cb.clear();failed.clear()
   m.uc.mem_write(spi,bytes(4096));assert m.run(0xe06d820)==1
   m.uc.mem_write(0x2300f382,b'\1');m.uc.mem_write(0x2300f375,b'\0')
   m.uc.mem_write(0x2300f377,b'\xb7\0')
   for p in (0x2300df78,0x2300df80,0x2300df64):m.put32(p,0)
   for i in range(2):m.put32(0x2300df68+i*4,0x23022501+i*4)
   m.put32(wire.TIMER+0x540,115)
   assert wire.cmd(m,'arm87')[0]==160
   for i in range(burst):
    t=10000+125*i
    wire.sof(m,t,i)
    wire.tick(m,t+80,10)
    assert m.u32(sync.D+24) in range(121,130),(i,wire.cmd(m).hex(),m.byte(sync.M.TICKS))
    m.put32(sync.e1.GRTC,t+103)
    m.run(0xe07efbc);assert m.byte(0x2300e1f1)==1
    if i==0:
     for _ in range(miss):
      m.put32(spi+0x108,0);m.run(0xe06d7a0);m.run(0xe07efbc)
      assert not cb and m.u32(q.Q+32)==0 and m.byte(0x2300e1f1)==1
     assert failed==[] and m.byte(0x2300f375)==miss,failed
    payload=bytes([0xa0,0xb7,i+1,0,255-i,255])
    m.uc.mem_write(rx,b'\0'+payload);m.put32(spi+0x70c,7);m.put32(spi+0x744,7);m.put32(spi+0x108,1);m.run(0xe06d7a0)
    assert m.byte(0x2300e1f1)==0
    m.run(0xe06d7a0)
   stats=wire.cmd(m)
   assert stats[0]==160 and m.u32(sync.D+72)==burst,(stats.hex(),m.u32(sync.D+72))
   assert m.u32(sync.D+44)>>16==burst//64
   wire.sof(m,t+5000)
   wire.tick(m,t+5050,10)
   assert m.u32(wire.TIMER+0x540)==115 and not m.u32(sync.D+20) and not m.u32(sync.D+24)
   depth=m.u32(q.Q+32);assert depth==min(8,burst)
   for j in range(depth):m.run(q.THREAD)
   amounts=list(range(1,min(8,burst+1)))
   if burst>=8:amounts.append(sum(range(8,burst+1)))
   assert cb==[bytes([1,0])+struct.pack('<hh',k,-k) for k in amounts],cb
   out.append((mode,rate,miss,burst,depth,len(failed),cb[0].hex()))
 return out

if __name__=='__main__':
 rows=chain(*sync.build())
 assert len(rows)==30
 print('PASS',len(rows),'SOF timer SPI FIFO recovery cases')



