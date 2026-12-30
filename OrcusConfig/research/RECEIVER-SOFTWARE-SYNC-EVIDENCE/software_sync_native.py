from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[2] if '__file__' in globals() and not str(__file__).startswith('<') else Path.cwd()
sys.path.insert(0,str(ROOT/'research/STOCK-FUNCTION-MAP-RECEIVER'))
from rate_lifecycle_native import Arm,IM,L,F,seed,enable,offer,worker,payload,CLASS,CTX,CONFIG,STABLE,BUSY,Q,CLASS_DONE,APP_COMPLETE,DRIVER,RATE,ALT_PUSH,ALT_COUNT,ALT_TICK,SOF,SOF_CUT,FIRST_CALLBACK
from hashlib import sha256
from struct import unpack
from unicorn import UC_HOOK_CODE
POOL=0x230058c4
def read(c,a,n):return bytes(c.uc.mem_read(a,n))
def get16(c,a):return int.from_bytes(read(c,a,2),'little')
def completion_chain():
 with Arm(IM,layout=L) as c:
  seed(c);enable(c)
  assert c.u32(CLASS+4)==CONFIG and c.u32(CONFIG+0xc)==POOL
  count,uninit=unpack('<HH',read(c,POOL+0x10,4))
  assert (count,uninit)==(256,256) and c.u32(POOL)==0 and c.u32(POOL+0x18)==0
  assert POOL!=0x230058a4 # previously located ordinary source FIFO
  base=c.u32(POOL+0x20);size=(c.byte(POOL+0x14)+0x1b)&~3
  assert size==36
  events=[];offers=[];seen_alloc=[];released=[]
  a,b=payload(1,0,2,-4),payload(0,-1,3,-6)
  # Explicit timepoint boundary for the existing K_NO_WAIT ordinary alloc.
  # No actual system clock or hardware is touched.
  def clock(a):
   # Existing SDK timepoint representation is a small local output. Native
   # allocation uses only zero payload size and no-wait in this test.
   a.uc.mem_write(a.reg('r0'),bytes(8));return 0
  c.stub(0xe0c2604,effect=clock)
  # No override of native pool allocation or native unref. Software controller
  # context exists solely for the generic buf-free lock/unlock wrappers.
  CONTROLLER=0x23022400;API=0x23022500;LOCK=0x23022600;UNLOCK=0x23022604
  c.put32(DRIVER+0x18,CONTROLLER);c.put32(CONTROLLER+8,API)
  c.put32(API+0x3c,LOCK|1);c.put32(API+0x40,UNLOCK|1)
  c.stub(LOCK,value=0);c.stub(UNLOCK,value=0)
  del c.stubs[0xe0bf5b4]
  def enqueue(cpu):
   d=cpu.reg('r1')
   assert cpu.u32(d+0xc)==cpu.u32(d+0x14)==STABLE and cpu.byte(d+9)==1 and cpu.byte(d+8)==1
   p=read(cpu,STABLE,8)
   events.append('accept'+str(len(offers)+1));offers.append([d,p])
   return 0
  c.stub(0xe0bf584,effect=enqueue)
  def trace(u,pc,n,data):
   if pc==0xe0b5d44:seen_alloc.append(c.reg('r0'))
   if pc==0xe0b5e40:released.append(c.reg('r0'));events.append('unref'+str(len(released)))
   if pc==APP_COMPLETE:events.append('complete_callback')
  c.add_hook(UC_HOOK_CODE,trace)
  offer(c,a);offer(c,b);worker(c)
  assert offers==[[base,a]] and get16(c,POOL+0x12)==255 and not released
  d1=offers[0][0]
  assert c.byte(d1+8)==1
  # Supplied ordinary matching completion is an explicit virtual boundary,
  # not a physical ACK. Existing callback should offer successor immediately.
  c.run(CLASS_DONE,CTX,d1,0,count=4000)
  d2=base+size
  assert offers==[[base,a],[d2,b]] and released==[d1]
  assert events==['accept1','complete_callback','accept2','unref1']
  assert get16(c,POOL+0x12)==254 and c.byte(d1+8)==0 and c.byte(d2+8)==1 and c.u32(POOL)==d1
  c.run(CLASS_DONE,CTX,d2,0,count=4000)
  assert released==[d1,d2] and c.u32(POOL)==d2 and c.u32(d2)==d1 and c.byte(d2+8)==0
  assert c.byte(Q+1)==1 and c.u32(BUSY)==0 and seen_alloc==[POOL,POOL]
  return dict(initial_capacity=count,initial_uninitialized=uninit,descriptor_stride=size,initial_pool_destroy_callback_absent=True,distinct_ordinary_source_fifo_and_descriptor_pool_free_objects=True,
    allocated_distinct_descriptor=True,actual_allocation_calls=len(seen_alloc),actual_unref_calls=len(released),
    immediate_successor_accepted_before_old_unref=True,ordinary_order_preserved=True,
    final_uninitialized=get16(c,POOL+0x12),final_recycled_descriptor_count=2,
    events=events,lower_enqueue_stub=True,lock_unlock_stubs=True,no_wait_timepoint_stub=True,actual_physical_delivery_unknown=True)
def sof_credit():
 with Arm(IM,layout=L) as c:
  seed(c);enable(c)
  assert IM.u32(0xe0c62f8)==0x0e0bf665
  c.uc.mem_write(RATE,b'\x40') # previously confirmed normal 4K
  markers=[];sent=[];prior=[]
  c.stub(FIRST_CALLBACK,effect=lambda a:prior.append(1) or 0)
  c.stub(0x230039a0,effect=lambda a:sent.append(read(a,a.reg('r2'),8)) or 0)
  def one():
   # Real class SOF dispatch reaches actual registered app SOF and the known
   # normal alternate-service prefix; stop before unrelated later branches.
   c.ends.add(SOF_CUT)
   c.run(0xe0bf664,CTX,count=2000)
   assert c.reg('pc')==SOF_CUT
   c.ends.clear()
   markers.append(c.byte(ALT_TICK))
  one();one();one();one()
  assert markers==[1,2,2,2] and not sent and c.byte(ALT_COUNT)==0
  p=payload(0,0,7,-2)
  c.uc.mem_write(0x23020000,p);c.run(ALT_PUSH,0x23020000)
  one();assert markers==[1,2,2,2,0] and sent==[p]
  assert len(prior)==5 and c.byte(ALT_COUNT)==0 and c.u32(BUSY)==1
  return dict(normal_mode_hz=4000,software_class_sof_dispatch=True,virtual_sof_callbacks=len(markers),
   divider_credit_while_idle=markers[:4],late_report_submitted_on_first_subsequent_callback=True,new_submission_callback_index=5,not_fixed_even_slot_grid=True,
   post_success_credit=markers[-1],software_marker_only=True,physical_token_phase_not_observed=True,
   prior_callback_stub=True,ordinary_app_later_tail_not_executed=True,endpoint_stub=True)
if __name__=='__main__':
 print(json.dumps(dict(stock_sha256=sha256(F.read_bytes()).hexdigest(),model_only=True,physical_tested=False,device_access=False,
 scope='ordinary receiver USB completion and software SOF only',native_groups=2,completion_chain=completion_chain(),sof_credit=sof_credit()),indent=2))
