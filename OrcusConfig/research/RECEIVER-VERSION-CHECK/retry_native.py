from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
import sys
from struct import pack,unpack
from hashlib import sha256
from unicorn import UC_HOOK_CODE
sys.path.insert(0,str((ROOT/'bin/source').resolve()))
from superlamzu.hexfile import Image
from superlamzu.emulation import Arm,MemoryLayout
F=next((ROOT/'bin/source/firmware/ORCUS/receiver').glob('*Dongle*capurad*'))
assert sha256(F.read_bytes()).hexdigest()=='3c78ed550e27544dda29ad9ac573768f2088fd6fc899fa7114a72496266bf4d3'
IM=Image(F)
L=MemoryLayout(ram_regions=((0x23000000,0x40000),),stack=0x23030000,stop=0x2303f000,copies=((0xe0c3abc,0x230017a0,0x2240),(0xe0c5cfc,0x230039e0,0x2080)))
Q=0x23006b18+1280; BUSY=0x23007a7c; RATE=0x23004443; FLAG=0x23008b7d
PEEK=0x23008b52; INPUT=0x23020000; MSG=0x23021000
FIRST=0x23001a0c; WAIT=0x230019c8; MAIN=0x230019bc; DONE=0x23001838

CLASS=0xe0c2e50; CONFIG=0xe0c32e0; DATA=0x23008348; CTX=0x23003f84
CALLBACK=0x23022500; DRIVER=0x23022600; DESC=0x23022700
ALLOC=0xe0be668; ENQUEUE=0xe0bf584; FREE=0xe0b5e40; SPEED=0xe0be7f0
def payload(b,w,x,y):return pack('<BbhhBB',b,w,x,y,0,0)
def signed(x):return x if x<0x80000000 else x-0x100000000
def one(mode,start):
 with Arm(IM,layout=L) as c:
  assert c.u32(0x23003c6c)==CLASS and c.u32(CLASS+8)==0xe0c330c and c.u32(0xe0c330c+4)==0xe0bf843
  assert c.u32(CLASS+4)==CONFIG and c.u32(CLASS+0x10)==DATA and c.u32(CONFIG+4)==CTX
  c.put32(CTX+4,DRIVER);c.put32(DATA+4,CALLBACK);c.put32(CALLBACK+0x18,0x23001839)
  c.put32(DATA+0x10,0 if mode=='inactive' else 1)
  context=[mode]; pending=[]; accepted=[]; calls=[]; offers=[]; results=[]
  def alloc(a):
   p=a.reg('r1');n=a.reg('r2');assert n==8
   x=bytes(a.uc.mem_read(p,n));calls.append('alloc');offers.append(x)
   if context[0]=='allocation_refused':return 0
   assert not pending
   a.uc.mem_write(DESC,bytes(32));a.put32(DESC+0xc,p);return DESC
  def enqueue(a):
   assert a.reg('r0')==CTX and a.reg('r1')==DESC
   calls.append('enqueue')
   if context[0]=='queue_refused':return 0xfffffff0
   p=bytes(a.uc.mem_read(a.u32(DESC+0xc),8));pending.append(p);accepted.append(p)
   return 0
  def free(a):
   assert a.reg('r0')==DESC and not pending;calls.append('free');return 0
  def trace(u,pc,n,d):
   if pc==0x23001a32:results.append(signed(c.reg('r0')))
  c.add_hook(UC_HOOK_CODE,trace)
  c.stub(SPEED,value=1);c.stub(ALLOC,effect=alloc);c.stub(ENQUEUE,effect=enqueue);c.stub(FREE,effect=free);c.stub(0x23003980,value=0)
  c.uc.mem_write(RATE,b'\x80');c.run(0xe0b2b28,2);c.run(0xe0b2b28,4);c.uc.mem_write(Q+2,bytes([start,start]));c.put32(BUSY,0);c.uc.mem_write(FLAG,b'\0')
  ps=[payload(1,1,11,-7),payload(0,-1,3,5)]
  for p in ps:c.uc.mem_write(INPUT,p);assert c.run(0x230018bc,2,INPUT,8)==1
  snapshot=bytes(c.uc.mem_read(Q,640))
  def worker():
   c.setreg('r6',PEEK);c.ends.add(WAIT);c.run(FIRST);assert c.reg('pc')==WAIT;c.ends.clear()
  worker()
  expected={'inactive':-13,'allocation_refused':-12,'queue_refused':-16}[mode]
  before={'inactive':[],'allocation_refused':['alloc'],'queue_refused':['alloc','enqueue','free']}[mode]
  assert results==[expected] and calls==before and not pending and not accepted and c.u32(BUSY)==0 and bytes(c.uc.mem_read(Q,640))==snapshot,(results,calls)
  # The original alternate-rate callback is a known ordinary candidate for
  # periodic service. At the native 8K rate it does not submit ring2.
  assert c.run(0xe0b2b78)==0
  for _ in range(2):c.run(0x23001d5c)
  assert calls==before and not pending and not accepted and c.u32(BUSY)==0 and bytes(c.uc.mem_read(Q,640))==snapshot
  # A later independent service opportunity is intentionally supplied, not discovered.
  context[0]='ok';c.put32(DATA+0x10,1)
  worker()
  assert accepted==[ps[0]] and pending==[ps[0]] and c.u32(BUSY)==1
  pending.pop();c.run(DONE)
  assert accepted==ps and pending==[ps[1]] and c.u32(BUSY)==1
  pending.pop();c.run(DONE)
  assert c.byte(Q+1)==1 and c.u32(BUSY)==0
  return dict(mode=mode,initial_slot=start,native_return=expected,native_boundary_calls=before,first_failure_retained_entire_ring=True,alternate_rate_callback_invocations_at_8k=2,alternate_callback_retried_ring2=False,explicit_later_worker_required_by_fixture=True,accepted_reports=[p.hex() for p in accepted],retired_once=True)
import json
if __name__=='__main__':
 print(json.dumps(dict(stock_sha256=sha256(F.read_bytes()).hexdigest(),scope='ordinary software submit, allocation/enqueue/free explicit fixtures',model_only=True,physical_tested=False,cases=[one(m,s) for m in ('inactive','allocation_refused','queue_refused') for s in (0,24)]),indent=2))
