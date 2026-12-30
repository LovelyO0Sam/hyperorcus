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

import json
CLASS=0xe0c2e50; CONFIG=0xe0c32e0; DATA=0x23008348; CTX=0x23003f84
TABLE=0xe0c30f0; DESCRIPTOR=0xe0c3738; APP_RECORD=0x23003c6c
REGISTER=0xe0bf8dc; ENABLE=0xe0bf762; DISABLE=0xe0bf740; CLASS_DONE=0xe0bf6aa
APP_COMPLETE=0xe0bd040; DESC=0x23022500; DRIVER=0x23022600
STABLE=0x23006b10
def payload(b,w,x,y):return pack('<BbhhBB',b,w,x,y,0,0)
def seed(c):
 assert c.u32(APP_RECORD)==CLASS and c.u32(CTX+0x10)==CLASS
 assert c.u32(TABLE)==0xe0bcfe7 and c.u32(TABLE+0x18)==APP_COMPLETE|1 and c.u32(TABLE+0x20)==0xe0b35a9
 assert c.u32(CLASS+0x10)==DATA and c.u32(CLASS+4)==CONFIG
 c.put32(CTX+4,DRIVER);c.put32(DATA+0x10,0)
 assert c.run(REGISTER,CLASS,DESCRIPTOR,0x5b,TABLE)==0
 assert c.u32(DATA+4)==TABLE and c.u32(DATA+8)==DESCRIPTOR and c.u32(DATA+0xc)==0x5b
 c.stub(0xe0bba0c,value=0) # optional ordinary enqueue-ready callback boundary
 c.stub(0x23003980,value=0)
 c.stub(0xe0be7f0,value=1)
 c.stub(0xe0bf5b4,value=0) # ordinary descriptor completion ownership boundary
 c.run(0xe0bcf8a);c.put32(BUSY,0);c.uc.mem_write(FLAG,b'\0')
 c.uc.mem_write(RATE,b'\x80')
def enable(c):
 c.run(ENABLE,CTX)
 assert c.u32(DATA+0x10)&1 and c.byte(APP_RECORD+0x5a)==1
def disable(c):
 c.run(DISABLE,CTX)
 assert not c.u32(DATA+0x10)&1 and c.byte(APP_RECORD+0x5a)==0
def offer(c,p):
 c.uc.mem_write(INPUT,p);assert c.run(0x230018bc,2,INPUT,8)==1
def worker(c):
 c.setreg('r6',PEEK);c.ends.add(WAIT);c.run(FIRST);assert c.reg('pc')==WAIT;c.ends.clear()
def done(c,status):
 c.uc.mem_write(DESC,bytes(32));c.put32(DESC+0xc,STABLE);c.put32(DESC+0x14,STABLE)
 c.uc.mem_write(DESC+0x10,bytes([8,0]));c.uc.mem_write(DESC+0x18,b'\x81')
 c.run(CLASS_DONE,CTX,DESC,status&0xffffffff)

# Known ordinary application lifecycle registration and dispatcher.
USBCTX=0x23005954; EVENT_CB=0xe0b3604; EV_REG=0xe0bf61c
LSTATE=0x23008c06; STACK_ENABLED=0x23008c05; SAVED_STATE=0x23008c04
CONF_READY=0x23008c0a; USBCTX_LINK=0x23007a80; EVENT_MSG=0x23022800
GATE=0x23007a8c; NOTIFY_LATCH=0x23007a88; OTHER_BUSY=0x23007a78
PUB=0xe0bf648; EVENT_QUEUE_PUT=0xe0b6f8c; CONSUMER=0xe0b6efc
EV_LIST=0x230082d0; EV_POOL=0x23005748; EV_WORK=0x23003a10; LIFE_NODES=0x23022900
def prep(c):
 seed(c);enable(c)
 assert c.u32(0xe0b38dc)==USBCTX and c.u32(0xe0b38e0)==EVENT_CB|1
 c.stub(0xe0bb4ec,value=0);c.stub(0xe0bb5dc,value=0) # ordinary mutex boundary
 c.put32(USBCTX+0x1c,0)
 assert c.run(EV_REG,USBCTX,EVENT_CB|1)==0 and c.u32(USBCTX+0x1c)==EVENT_CB|1
 assert c.run(EV_REG,USBCTX,EVENT_CB|1)==0xffffff88
 c.put32(USBCTX_LINK,USBCTX);c.uc.mem_write(USBCTX+0x70,b'\x03') # virtual initialized ordinary context
 c.uc.mem_write(LSTATE,b'\x02');c.uc.mem_write(STACK_ENABLED,b'\x01')
 c.uc.mem_write(SAVED_STATE,b'\x00');c.uc.mem_write(CONF_READY,b'\x00')
 c.put32(GATE,0);c.put32(NOTIFY_LATCH,0);c.put32(OTHER_BUSY,0)
 calls=[]
 def stack_boundary(name):
  def f(a):
   assert a.reg('r0')==USBCTX
   calls.append(name)
   return 0
  return f
 c.stub(0xe0be918,effect=stack_boundary('stack-enable-boundary'))
 c.stub(0xe0be974,effect=stack_boundary('stack-disable-boundary'))
 # Ordinary native software posts after certain states. Do not consume it or infer
 # external behavior from the accepted software queue post.
 c.stub(0xe0bb370,effect=lambda a:calls.append('software-message-post-boundary') or 0)
 sent=[]
 c.stub(0x230039a0,effect=lambda a:sent.append(bytes(a.uc.mem_read(a.reg('r2'),8))) or 0)
 a=payload(1,1,5,-3);b=payload(0,-1,8,2)
 offer(c,a);offer(c,b);worker(c)
 assert sent==[a] and c.u32(BUSY)==1 and c.byte(FLAG)==0
 return calls,sent,a,b
def snap(c,event):
 return dict(event_code=event,mode=c.byte(LSTATE),saved_mode=c.byte(SAVED_STATE),enabled=c.byte(STACK_ENABLED),gate=c.u32(GATE),motion_busy=c.u32(BUSY),ordinary_read_index=c.byte(Q+3),direct_flag=c.byte(FLAG))
def pump(c,events,initial_ring):
 # Actual ordinary software publisher -> FIFO event nodes -> actual consumer
 # -> registered app lifecycle callback. Only ordinary pool/wake are stubs.
 allocated=[];released=[];states=[];wakes=[];pub_calls=[]
 c.put32(EV_LIST,0);c.put32(EV_LIST+4,0)
 def alloc(a):
  assert a.reg('r0')==EV_POOL
  node=LIFE_NODES+32*len(allocated)
  allocated.append(node);a.uc.mem_write(node,bytes(32));a.put32(a.reg('r1'),node);return 0
 def free(a):
  assert a.reg('r0')==EV_POOL
  node=a.reg('r1');assert node==allocated[len(released)]
  event=c.byte(node+8)
  assert bytes(c.uc.mem_read(Q,640))==initial_ring
  states.append(snap(c,event));released.append(node);return 0
 c.stub(0xe0bb314,effect=alloc);c.stub(0xe0c1f84,effect=free)
 c.stub(0xe0bbaec,effect=lambda a:wakes.append(1) or 0)
 for ev in events:
  c.run(PUB,USBCTX,ev,0)
 assert len(allocated)==len(events)==len(wakes)
 node=c.u32(EV_LIST);queued=[]
 while node:
  assert len(queued)<len(events) and c.u32(node+4)==USBCTX
  queued.append(c.byte(node+8));node=c.u32(node)
 assert queued==list(events) and not released
 for i in range(len(events)):
  c.run(CONSUMER,EV_WORK)
  assert len(released)==i+1
 assert len(wakes)==2*len(events)-1
 assert [x["event_code"] for x in states]==list(events),(states,allocated,released,hex(c.u32(EV_LIST)),hex(c.byte(USBCTX+0x70)),wakes)
 assert released==allocated and c.u32(EV_LIST)==0 and c.u32(EV_LIST+4)==0
 return states,dict(nodes_allocated=len(allocated),nodes_released=len(released),wake_boundary_calls=len(wakes),explicit_worker_services=len(events),queued_codes=queued,actual_consumer_dispatch_order=True)
def case(name,events,expect_mode,expect_saved=None):
 with Arm(IM,layout=L) as c:
  calls,sent,a,b=prep(c)
  initial_ring=bytes(c.uc.mem_read(Q,640))
  steps,queue=pump(c,events,initial_ring)
  assert sent==[a] and c.u32(BUSY)==0 and c.byte(LSTATE)==expect_mode
  if expect_saved is not None:assert c.byte(SAVED_STATE)==expect_saved
  return dict(name=name,events=steps,event_queue=queue,external_ordinary_boundaries=calls,pending_ring_byte_identical=True,no_new_offers_during_events=True)
def delayed_completion():
 with Arm(IM,layout=L) as c:
  calls,sent,a,b=prep(c);initial_ring=bytes(c.uc.mem_read(Q,640))
  steps,queue=pump(c,(3,2),initial_ring)
  assert c.u32(BUSY)==0 and bytes(c.uc.mem_read(Q,640))==initial_ring
  # Completion is a stipulated delayed ordinary software event, not a proven
  # valid physical transfer after suspend. Ring guard has no busy owner.
  done(c,0)
  assert bytes(c.uc.mem_read(Q,640))==initial_ring and c.u32(BUSY)==0 and sent==[a]
  worker(c);assert sent==[a,a] and c.u32(BUSY)==1
  return dict(event_queue=queue,old_completion_supplied_after_paused_resume=True,ring_head_retained_after_old_completion=True,
    explicit_later_worker_offers_same_payload_twice_in_fixture=True,physical_duplicate_or_old_completion_reachability_proven=False)
def no_ready():
 with Arm(IM,layout=L) as c:
  calls,sent,a,b=prep(c);disable(c)
  assert c.byte(APP_RECORD+0x5a)==0 and c.byte(APP_RECORD+0xb6)==0 and c.byte(APP_RECORD+0x112)==0
  initial_ring=bytes(c.uc.mem_read(Q,640))
  steps,queue=pump(c,(3,2),initial_ring)
  assert steps[0]["motion_busy"]==1 and steps[0]["gate"]==0 and steps[1]["motion_busy"]==0 and steps[1]["mode"]==2
  assert sent==[a]
  return dict(name="no_class_ready_control",events=steps,event_queue=queue,conditional_ready_state_fixture=True)
if __name__=="__main__":
 print(json.dumps(dict(stock_sha256=sha256(F.read_bytes()).hexdigest(),model_only=True,physical_tested=False,device_access=False,
    ordinary_stack_controller_and_pool_wake_are_stubs=True,
    cases=[case("pause_resume_like",(3,2),2,2),case("stack_remove_ready_config_like",(1,0,5),2),case("reset_config_like",(4,5),2),case("duplicate_pause_then_resume_like",(3,3,2),3,3)],
    no_ready_control=no_ready(),delayed_completion=delayed_completion()),indent=2))
