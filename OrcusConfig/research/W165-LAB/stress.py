from stall import *
from combined import wire,sync
def main():
 b,im=build()
 with fixture(im) as (m,out,failed,writes):
  m.uc.mem_map(wire.G,4096)
  m.stub(0xe0745bc,1);m.run(b.symbols['init65'],2)
  for p in (sync.e1.TIMER_READY,sync.e1.SENSOR_READY):m.uc.mem_write(p,b'\1')
  m.uc.mem_write(sync.e1.TRANSPORT,b'\0');m.uc.mem_write(sync.M.TICKS,bytes([8]))
  for off,value in [(0x540,115),(0x200,1),(0x304,0x10000),(0x54c,0),(0xcc,0),(0x1cc,0)]:m.put32(wire.TIMER+off,value)
  assert wire.cmd(m,'arm87')[0]==160
  expected=[]
  t=0
  for cycle in range(96):
   if cycle:m.run(POLL)
   assert m.byte(BUSY)==1 and m.byte(AGE)==0
   for j in range(32):
    t+=125;wire.sof(m,t,t//125);wire.tick(m,t+80,10)
    if j==31 and cycle%3==0:complete(m,cycle)
    m.run(POLL)
   if cycle%3==0:
    assert m.u32(NV+256)==32;m.put32(NV+256,0);m.run(ISR)
    expected.append(q.decode(q.payload(cycle)));m.run(q.THREAD)
   elif cycle%3==1:
    m.put32(spi+0x104,1);m.run(POLL)
   else:
    complete(m,cycle,5,7);m.run(ISR)
   assert m.byte(BUSY)==0 and not m.u32(q.Q+32) and out==expected and not failed
   m.run(POLL);complete(m,cycle+100);m.run(ISR);m.run(ISR);m.run(q.THREAD)
   expected.append(q.decode(q.payload(cycle+100)))
   assert out==expected and not m.u32(q.Q+32)
  assert m.u32(sync.D+24) in range(121,130)
  wire.sof(m,t+5000);wire.tick(m,t+5050,10)
  assert not m.u32(sync.D+24) and m.u32(wire.TIMER+0x540)==115
  print('PASS',cycle+1,'consecutive faults',len(out),'exact callbacks, timer restored')
if __name__=='__main__':main()
