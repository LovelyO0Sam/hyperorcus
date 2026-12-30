from test134 import *
from phase_spi_tx_init_candidate import setup,spi,tx,rx
from contextlib import contextmanager
import itertools
POLL=0xe07eff4
ISR=0xe06d7c4
BUSY=0x2300e1ec
AGE=0x2300f370
NV=0xe000e134
@contextmanager
def fixture(im,mode=0,rate=8,mask=0):
 with Arm(im,layout=S.LAYOUT) as m:
  for a in (spi,0x2fc0e000,M.TIMER):m.uc.mem_map(a,4096)
  m.put32(0x23006d04,spi)
  for a in (0xe06d790,0xe08047e,0xe080496,0xe0804ae,0xe075850,0xe07580c):m.stub(a,value=0)
  m.put32(0x2300bb80,1);m.put32(0x2300bb84,1)
  m.uc.mem_write(BUSY,bytes(1))
  m.uc.mem_map(0xe000e000,4096);m.put32(NV,32)
  for p in (0xe075880,0xe0753c0,0xe07d788,0xe07eeec):m.stub(p,value=0)
  conf=0x23022100;m.put32(0x2300d390,conf);m.put32(conf+0x47,0xe07ef19)
  out=[];failed=[];writes=[]
  m.stub(motion.NATIVE_CALLBACK,effect=lambda c:out.append(cb(c)) or 0)
  w.configure(m,mode,0,rate)
  m.uc.mem_write(spi,bytes(4096));assert m.run(0xe06d844)==1
  m.uc.mem_write(0x2300f37d,b'\1');m.uc.mem_write(AGE,b'\0')
  m.uc.mem_write(0x2300f372,b'\xb7\0')
  for p in (0x2300df78,0x2300df80,0x2300df64):m.put32(p,0)
  for j in range(2):
   m.put32(0x2300df68+4*j,0x23022501+4*j)
   m.stub(0x23022500+4*j,effect=lambda c,k=j:failed.append(k) or 0)
  m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
  m.run(POLL);assert m.byte(BUSY)==1 and m.u32(0x2300bb84)==0
  m.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,n,v,d:writes.append((p,v)) if p>=0x40000000 else None)
  yield m,out,failed,writes
  assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask and m.uc.reg_read(UC_ARM_REG_BASEPRI)==0
def complete(m,i,n=7,t=7):
 m.uc.mem_write(rx,b'\0'+q.payload(i));m.put32(spi+0x70c,n);m.put32(spi+0x744,t);m.put32(spi+0x108,1)
def repeat(m,n):
 for _ in range(n):m.run(POLL)
def run():
 b,im=build()
 old=Image(ROOT/'release/W162-R38-EXPERIMENTAL/Mouse/W162-CPURAD.hex')
 with fixture(old) as (m,out,failed,writes):
  repeat(m,64);assert failed==[0,1]*32 and m.byte(BUSY)==1 and not writes
 cases=0
 for mode,rate,mask,kind in itertools.product((0,1),(1,2,4,8),(0,1),('stop','lost','short_rx','short_tx','late','no_ack','active','disabled')):
  with fixture(im,mode,rate,mask) as (m,out,failed,writes):
   repeat(m,31)
   assert not failed and not writes and m.byte(AGE)==31,(failed,writes,m.byte(AGE))
   if kind=='lost':complete(m,5)
   if kind=='disabled':m.put32(NV,0)
   if kind=='active':m.put32(NV+512,32)
   m.put32(spi+0x104,1)
   repeat(m,1)
   if kind in ('disabled','active'):
    assert not writes and m.byte(BUSY)==1
    continue
   if kind=='lost':
    repeat(m,3)
    assert writes==[(NV+256,32)],writes
    m.run(ISR)
   else:
    assert writes==[(spi+0x104,0),(spi+4,1)],writes
    repeat(m,10)
    assert len(writes)==2 and m.byte(BUSY)==1 and not failed
    if kind=='no_ack':continue
    if kind=='stop':
     m.put32(spi+0x104,1);repeat(m,1)
    else:
     complete(m,5,3 if kind=='short_rx' else 7,5 if kind=='short_tx' else 7)
     m.run(ISR)
   assert not m.byte(BUSY) and m.u32(0x2300bb84)==1 and not m.u32(0x2300df7c)
   m.run(ISR)
   expected=[q.decode(q.payload(5))] if kind in ('lost','late') else []
   assert m.u32(q.Q+32)==len(expected)
   m.run(POLL);assert m.byte(BUSY)==1 and not m.byte(AGE)
   complete(m,6);m.run(ISR);expected.append(q.decode(q.payload(6)))
   for _ in expected:m.run(q.THREAD)
   assert out==expected and not failed and not m.u32(q.Q+32)
   cases+=1
 faults=[(spi+0x500,0),(spi+0x304,0),(spi+0x73c,tx+4),(spi+0x704,rx+4),(spi+0x708,9),(spi+0x740,9),(0x2300bb7c,tx+1),(0x2300bb78,rx+1),(0x2300d390,0),(0x23006d04,0),(tx,0x17),(0x23022147,0)]
 for a,v in faults:
  with fixture(im) as (m,out,failed,writes):
   repeat(m,31);m.put32(a,v);repeat(m,1)
   assert not writes and failed==[0,1] and m.byte(BUSY)==1,(hex(a),writes,failed)
 return dict(total=128,release_and_next=cases,held=128-cases,foreign=len(faults),baseline_synthetic_failure_pairs=32,device=False)
if __name__=='__main__':
 r=run();print(r);(LAB/'stall.json').write_text(json.dumps(r,indent=2))
