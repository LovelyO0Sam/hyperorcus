import json
from pathlib import Path
import sys
from struct import pack,unpack
from hashlib import sha256
from unicorn import UC_HOOK_CODE
ROOT=Path(__file__).resolve().parents[2] if '__file__' in globals() and not str(__file__).startswith('<') else Path.cwd()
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
# Known ordinary decoded local source FIFO; no receive/parser or device path.
FIFO=0x230058a4; FIFO_INIT=0xe0c2144; FIFO_PUT=0xe0c2154; FIFO_GET=0xe0bb67c
ALLOC_SHIM=0xe0c27ba; HEAP_RELEASE=0xe0c1f18
NOTICE=0xe0b270c; NOTICE_GATE=0x23007a8c; NOTICE_LATCH=0x23007a88
MOCK_POOL=0x2301f000; MOCK_ALLOC=0x2301e000
MAX_INSTRUCTIONS=2000
def report(b,w,x,y):return pack('<BbhhBB',b,w,x,y,0,0)
def read(c,a,n):return bytes(c.uc.mem_read(a,n))
def source_record(p):return bytes(4)+bytes([8,2])+p
def direct_source():
 with Arm(IM,layout=L) as c:
  allocations=[]; releases=[]; offers=[]
  raw_bases=[0x23022000,0x23022100]
  def allocator(cpu):
   allocations.append([cpu.reg('r0'),cpu.reg('r1'),cpu.reg('r2')])
   return raw_bases[len(allocations)-1]
  def release(cpu):
   pool,raw=cpu.reg('r0'),cpu.reg('r1')
   releases.append([pool,raw])
   # Simulate fixture allocator reusing freed storage. Source is not live after free.
   cpu.uc.mem_write(raw+4,b'\xa5'*14)
   return 0
  def offer(cpu):
   assert cpu.reg('r1')==8
   offers.append(read(cpu,cpu.reg('r2'),8));return 0
  c.stub(MOCK_ALLOC,effect=allocator);c.stub(HEAP_RELEASE,effect=release)
  c.stub(0x230039a0,effect=offer)
  c.put32(NOTICE_GATE,0); c.put32(NOTICE_LATCH,0)
  c.run(FIFO_INIT,FIFO)
  assert [c.u32(FIFO+i) for i in (0,4,8,12)]==[0,0,FIFO+8,FIFO+8]
  c.run(0xe0b2b28,2);c.run(0xe0b2b28,4);c.uc.mem_write(RATE,b'\x80')
  c.put32(BUSY,0); c.uc.mem_write(FLAG,b'\x00')
  payload=[report(1,0,15,-7),report(0,-1,-6,11)]
  msg=[]
  for p in payload:
   a=c.run(ALLOC_SHIM,MOCK_POOL,0,14,MOCK_ALLOC|1)
   assert c.u32(a-4)==MOCK_POOL
   msg.append(a)
   c.uc.mem_write(a,source_record(p))
   assert c.run(FIFO_PUT,FIFO,a)==0
  assert allocations==[[MOCK_POOL,4,18],[MOCK_POOL,4,18]]
  assert [c.u32(FIFO),c.u32(FIFO+4),c.u32(msg[0]),c.u32(msg[1])]==[msg[0],msg[1],msg[1],0]
  c.ends.add(0x23001a3e)
  c.run(MAIN,count=MAX_INSTRUCTIONS)
  assert c.reg('pc')==0x23001a3e and c.u32(FIFO)==c.u32(FIFO+4)==msg[1]
  assert releases==[[MOCK_POOL,raw_bases[0]]] and offers==payload[:1]
  c.run(MAIN,count=MAX_INSTRUCTIONS)
  assert c.reg('pc')==0x23001a3e and c.u32(FIFO)==c.u32(FIFO+4)==0
  assert releases==[[MOCK_POOL,b] for b in raw_bases] and offers==payload[:1]
  assert [read(c,a,14) for a in msg]==[b'\xa5'*14]*2
  c.ends.clear(); c.run(DONE,count=MAX_INSTRUCTIONS);assert offers==payload
  c.run(DONE,count=MAX_INSTRUCTIONS); assert c.u32(BUSY)==0
  assert c.run(FIFO_GET,FIFO,0,0,0)==0
  return dict(native=["generic allocation shim","generic FIFO init/append/get","ordinary worker receive/route/copy","allocator release shim","ordinary completion"],stub_boundaries=["fixture allocator callback","fixture lower heap release and freed storage reuse","fixture endpoint"],same_order_after_source_reuse=True,source_fifo_empty=True,allocations=allocations,releases=releases,offers=[list(x) for x in offers])
def wrapper_ownership():
 # An isolated ordinary generic queue API call, not identified app producer callsite.
 with Arm(IM,layout=L) as c:
  queue=0x23022000; data=0x23022104; node=0x23022204
  released=[]; alloc=[]
  c.run(FIFO_INIT,queue)
  payload=source_record(report(0,1,4,-3))
  c.put32(data-4,MOCK_POOL); c.uc.mem_write(data,payload); c.put32(node-4,MOCK_POOL)
  c.stub(0xe0bca18,effect=lambda a:alloc.append(a.reg('r0')) or node)
  c.stub(HEAP_RELEASE,effect=lambda a:released.append([a.reg('r0'),a.reg('r1')]) or 0)
  c.put32(L.stack,1) # generic internal append flag, fixture only
  assert c.run(0xe0c205c,queue,0,data,1)==0
  assert alloc==[8] and c.u32(queue)==c.u32(queue+4)==node and c.u32(node)==1 and c.u32(node+4)==data
  result=c.run(FIFO_GET,queue,0,0,0)
  assert result==data and c.u32(queue)==c.u32(queue+4)==0
  assert released==[[MOCK_POOL,node-4]] and read(c,data,len(payload))==payload
  c.run(0xe0c27ea,result)
  assert released==[[MOCK_POOL,node-4],[MOCK_POOL,data-4]]
  return dict(native=["generic appended allocation-wrapper node","generic pop/unwrap","allocator release shim"],stub_boundaries=["8-byte wrapper allocation","lower heap release"],explicit_app_producer_unknown=True,wrapper_freed_on_pop=True,payload_released_separately=True)
def empty_wait():
 with Arm(IM,layout=L) as c:
  c.run(FIFO_INIT,FIFO);assert c.run(FIFO_GET,FIFO,0,0,0)==0
  c.ends.add(0xe0bbf00)
  c.run(FIFO_GET,FIFO,0,0xffffffff,0xffffffff,count=MAX_INSTRUCTIONS)
  assert c.reg('pc')==0xe0bbf00
  assert c.reg('r0')==FIFO+8 and read(c,c.reg('sp'),8)==b'\xff'*8
  return dict(native="generic FIFO get, empty/no wait and empty/infinite timeout prefixes",stopped_at="scheduler wait boundary",wait_list=hex(c.reg('r0')),timeout_words=[hex(x) for x in unpack('<II',read(c,c.reg('sp'),8))],thread_scheduling_not_emulated=True)
def coalesced_notice():
 with Arm(IM,layout=L) as c:
  posts=[]
  c.stub(0xe0bbaf8,effect=lambda a:posts.append([a.reg('r0'),a.reg('r1'),a.reg('r2'),a.reg('r3')]) or 0)
  c.put32(NOTICE_GATE,0);c.put32(NOTICE_LATCH,0);c.run(NOTICE)
  assert not posts and c.u32(NOTICE_LATCH)==0
  c.put32(NOTICE_GATE,1);c.run(NOTICE)
  assert len(posts)==1 and c.u32(NOTICE_LATCH)==1
  c.run(NOTICE);c.run(NOTICE)
  assert len(posts)==1
  assert posts[0][0]!=FIFO
  return dict(native="actual ordinary notification and helper",stub_boundary="generic software post/scheduler",posts=[[hex(v) for v in p] for p in posts],ordinary_source_fifo=hex(FIFO),different_object=True,repeat_coalesces=True,consumer_or_latch_rearm_not_proven=True)
if __name__=="__main__":
 print(json.dumps(dict(model_only=True,physical_tested=False,stock_sha256=sha256(F.read_bytes()).hexdigest(),scope="ordinary accepted source and generic software queue only",direct_source=direct_source(),generic_wrapper=wrapper_ownership(),empty_wait=empty_wait(),coalesced_notice=coalesced_notice()),indent=2))
