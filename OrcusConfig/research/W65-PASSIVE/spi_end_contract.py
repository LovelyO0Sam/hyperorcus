"""Original and W65 native SPIM END callback replay, no hardware I/O."""
from firmware import *
from itertools import product
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
from minimal_build_replay import spi,rx,tx
IRQ_SPI=0xe06d7a0
def scenario(im,end,busy,handler,n):
 with Arm(im,layout=S.LAYOUT) as c:
  from minimal_build_replay import setup
  setup(c,init=True)
  for stub in (0xe075858,0xe075398,0xe07d750,0xe087d88,0xe07eeb4,0xe08046e,0xe080412):c.stub(stub,value=0)
  calls=[];c.stub(0xe0757e4,effect=lambda m:calls.append((m.reg('r0'),m.reg('r1'))))
  conf=0x23022100;c.put32(0x2300d390,conf);c.put32(conf+0x47,(0xe0757e4|1) if handler else 0)
  c.put32(motion.CALLBACK,motion.NATIVE_CALLBACK|1) if 'motion' in globals() else None
  # Use the exact original IRQ's literal pointer fields; do not invent addresses.
  ptr=[im.u32(a) for a in range(0xe06d804,0xe06d81c,4)]
  c.put32(ptr[0],spi)
  c.uc.mem_write(ptr[1],bytes([busy]))
  c.put32(ptr[2]+4,conf)
  c.put32(ptr[3],rx)
  c.uc.mem_write(ptr[4],bytes([n]))
  c.put32(spi+0x108,end)
  writes=[];reads=[]
  c.add_hook(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.append(p) if spi<=p<spi+4096 else None)
  c.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append((p-spi,v)) if spi<=p<spi+4096 else None)
  c.run(IRQ_SPI)
  # Native callback must be invoked only for real END, busy, non-null handler.
  assert calls==([(rx+1,n)] if end and busy and handler else []),calls
  assert (0x108,0) in writes if end else not writes,writes
  assert (4,1) in writes if end and busy else (4,1) not in writes,writes
  return dict(calls=calls,reads=reads,writes=writes,busy=c.byte(ptr[1]))
def main():
 b,im=build();rows=[]
 for end,busy,handler,n in product((0,1),(0,1),(0,1),(1,2,6,8,9)):
  a=scenario(b.image,end,busy,handler,n);z=scenario(im,end,busy,handler,n)
  assert a==z,(end,busy,handler,n,a,z)
  rows.append(dict(end=end,busy=busy,handler=handler,length=n,result=z))
 d=dict(model_only=True,physical_tested=False,case_count=len(rows),rows=rows)
 with (LAB/'spi_end_contract.json').open('x') as f:json.dump(d,f,indent=2)
 print('PASS:',len(rows),'native IRQ callback equivalence cases')
if __name__=='__main__':main()
