from firmware import *
from minimal_build_replay import setup,spi,rx,tx
from itertools import product
IRQ_SPI=0xe06d7a0
def case(b,im,end,busy,good_handler,ready,n,cmd,good_tx,good_rx,seed):
 with Arm(im,layout=S.LAYOUT) as m:
  setup(m,init=True)
  for stub in (0xe075858,0xe075398,0xe07d750,0xe087d88,0xe07eeb4,0xe08046e,0xe080412):m.stub(stub,value=0)
  m.uc.mem_map(e1.GRTC&~4095,4096);m.uc.mem_map(e1.GPIO,4096)
  m.stub(0xe0745bc,1);m.run(b.symbols['init65'],2)
  m.put32(D,seed);m.put32(D+28,seed);m.uc.mem_write(D+56,b'\1');m.put32(e1.GRTC,100);m.put32(e1.GRTC+4,0);m.put32(e1.GPIO+12,0)
  for p in (e1.SENSOR_READY,e1.TIMER_READY):m.uc.mem_write(p,bytes([ready]))
  seen=[]
  def cb(c):
   seen.append((c.reg('r0'),c.reg('r1'),c.reg('sp')%8))
   c.put32(e1.GRTC,108);c.put32(e1.GPIO+12,256)
   for i in (0,1,2,3,12):c.setreg('r'+str(i),0xdead0000+i)
   return 0xdead0000
  h=0xe07eee0 if good_handler else 0xe0757e4;m.stub(h,effect=cb)
  conf=0x23022100;ptr=[im.u32(a) for a in range(0xe06d804,0xe06d81c,4)]
  m.put32(ptr[0],spi);m.uc.mem_write(ptr[1],bytes([busy]));m.put32(ptr[2]+4,conf);m.put32(conf+0x47,h|1)
  m.put32(ptr[3],rx if good_rx else 0x23020000);m.uc.mem_write(ptr[4],bytes([n]));m.put32(spi+0x108,end)
  m.put32(0x2300bb7c,tx if good_tx else 0xdead0000);m.uc.mem_write(tx,bytes([cmd]))
  reads=[];writes=[]
  m.add_hook(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.append(p))
  m.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append((p,v)) if 0x40000000<=p<0x60000000 else None)
  for i in range(4,12):m.setreg('r'+str(i),0xa500+i)
  m.run(IRQ_SPI)
  active=bool(end and busy)
  motion=active and ready and good_handler and good_rx and good_tx and n in (6,8) and cmd==0x16
  sample=motion and (seed+1)%64<=1
  assert seen==([((rx if good_rx else 0x23020000)+1,n,0)] if active else []),seen
  vals=struct.unpack('<12I',bytes(m.uc.mem_read(D,48)))
  assert vals[0]==seed+int(active and ready),vals
  assert vals[7]==seed+int(motion and n==6) and vals[8]==int(motion and n==8),vals
  assert vals[1]==int(sample),vals
  if sample:assert vals[2]==8*65537 and vals[3:5]==(1,0),vals
  else:assert vals[1:7]==(0,)*6,vals
  assert m.u32(D+52)==0
  if active and not motion:assert m.byte(D+56)==0
  assert all(m.reg('r'+str(i))==0xa500+i for i in range(4,12))
  assert m.reg('sp')==S.LAYOUT.stack
  assert all(p in (spi+0x108,spi+4) for p,v in writes)
  assert len([p for p in reads if p in (e1.GRTC,e1.GRTC+4,e1.GPIO+12)])==int(sample)*6
  if not good_tx:assert 0xdead0000 not in reads
  assert (tx in reads)==bool(active and ready and good_handler and good_rx and good_tx and n in (6,8))
  return int(motion),int(sample)
if __name__=='__main__':
 b,im=build();tested=motions=samples=0
 for args in product((0,1),(0,1),(0,1),(0,1),(1,6,8),(0x16,0x42),(0,1),(0,1),(0,63)):
  q,s=case(b,im,*args);motions+=q;samples+=s;tested+=1
 print('PASS',tested,'cases; motion',motions,'sampled',samples)
 (LAB/'classification.json').write_text(json.dumps(dict(cases=tested,motion=motions,sampled=samples,model_only=True,unknown_pointer_dereferenced=False,hardware_tested=False),indent=2))
