from firmware import *
from itertools import product
from minimal_build_replay import setup,spi,rx
IRQ_SPI=0xe06d7a0
def case(b,im,end,busy,handler,ready,count,pin0,pin1,valid):
 with Arm(im,layout=S.LAYOUT) as m:
  setup(m,init=True)
  for stub in (0xe075858,0xe075398,0xe07d750,0xe087d88,0xe07eeb4,0xe08046e,0xe080412):m.stub(stub,value=0)
  m.uc.mem_map(e1.GRTC&~4095,4096);m.uc.mem_map(e1.GPIO,4096)
  m.stub(0xe0745bc,1);m.run(b.symbols['init65'],2)
  m.put32(D,count);m.put32(e1.GRTC,100);m.put32(e1.GRTC+4,0 if valid else 1<<31);m.put32(e1.GPIO+12,pin0<<8)
  for p in (e1.SENSOR_READY,e1.TIMER_READY):m.uc.mem_write(p,bytes([ready]))
  seen=[]
  def cb(c):
   seen.append((c.reg('r0'),c.reg('r1'),c.reg('r2'),c.reg('sp')%8))
   c.put32(e1.GRTC,108);c.put32(e1.GPIO+12,pin1<<8)
   for i in (0,1,2,3,12):c.setreg('r'+str(i),0xdead0000+i)
   return 0xdead0000
  m.stub(0xe0757e4,effect=cb)
  conf=0x23022100;ptr=[im.u32(a) for a in range(0xe06d804,0xe06d81c,4)]
  m.put32(ptr[0],spi);m.uc.mem_write(ptr[1],bytes([busy]));m.put32(ptr[2]+4,conf)
  m.put32(conf+0x47,(0xe0757e4|1) if handler else 0);m.put32(ptr[3],rx);m.uc.mem_write(ptr[4],b'\x06');m.put32(spi+0x108,end)
  reads=[];writes=[]
  m.add_hook(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.append(p) if p>=0x40000000 and p<0x60000000 else None)
  m.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append((p,v)) if p>=0x40000000 and p<0x60000000 else None)
  for i in range(4,12):m.setreg('r'+str(i),0xa500+i)
  m.run(IRQ_SPI)
  active=bool(end and busy and handler)
  sample=active and ready and (count+1)%64==0
  vals=struct.unpack('<12I',bytes(m.uc.mem_read(D,48)))
  assert len(seen)==int(active),seen
  if active:assert seen[0][:2]==(rx+1,6) and seen[0][3]==0,seen
  assert vals[0]==count+int(active and ready),vals
  assert vals[1]==int(sample),vals
  if sample:assert vals[2]==(8*65537 if valid else 65535) and vals[3:5]==(1-pin0,1-pin1),vals
  else:assert vals[1:7]==(0,)*6,vals
  assert m.u32(D+52)==0
  assert all(m.reg('r'+str(i))==0xa500+i for i in range(4,12)),[m.reg('r'+str(i)) for i in range(4,12)]
  assert m.reg('sp')==S.LAYOUT.stack
  assert all(p in (spi+0x108,spi+4) for p,v in writes),writes
  assert len([p for p in reads if p in (e1.GRTC,e1.GRTC+4,e1.GPIO+12)])==int(sample)*6,reads
  return int(sample)
if __name__=='__main__':
 b,im=build();tested=samples=0
 for args in product((0,1),(0,1),(0,1),(0,1),(0,63,64,127),(0,1),(0,1),(0,1)):
  samples+=case(b,im,*args);tested+=1
 print('PASS',tested,'cases, sampled',samples,'no diagnostic MMIO writes')
 (LAB/'replay-result.json').write_text(json.dumps(dict(cases=tested,sampled=samples,model_only=True,hardware_tested=False,diagnostic_mmio_writes=0),indent=2))
