from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[2] if '__file__' in globals() and not str(__file__).startswith('<') else Path.cwd()
# Existing normal trusted local fixture only; never import DeepSeek scripts.
sys.path.insert(0,str(ROOT/'research/STOCK-FUNCTION-MAP-RECEIVER'))
from rate_lifecycle_native import Arm,IM,L,F,seed,enable,offer,worker,payload,CLASS,CTX,DESC,STABLE,BUSY,Q,CLASS_DONE,APP_COMPLETE,APP_RECORD,DATA,DRIVER
from hashlib import sha256
from unicorn import UC_HOOK_CODE
USBCTX=0x23005954
CFG=0x23023000; CFG_DESC=0x23023100; CLASSNODE=0x23023200
STACK_DISABLE=0xe0be974
def run_one(dequeue_status):
 with Arm(IM,layout=L) as c:
  seed(c);enable(c)
  events=[];enqueued=[];descriptor_releases=[];app_callbacks=[];config_results=[]
  p=payload(1,0,8,-6)
  def alloc(a):
   assert a.reg('r1')==0
   a.uc.mem_write(DESC,bytes(32));a.uc.mem_write(DESC+8,b'\x01')
   return DESC
  def enqueue(a):
   assert a.reg('r1')==DESC and a.u32(DESC+0xc)==a.u32(DESC+0x14)==STABLE
   assert a.byte(DESC+9)==1
   enqueued.append(DESC)
   return 0
  c.stub(0xe0b5d44,effect=alloc)
  c.stub(0xe0bf584,effect=enqueue)
  c.stub(0xe0bf5b4,effect=lambda a:descriptor_releases.append(a.reg('r1')) or 0)
  offer(c,p);worker(c)
  assert enqueued==[DESC] and c.u32(BUSY)==1
  old_ring=bytes(c.uc.mem_read(Q,640))
  # Only a virtual single ordinary existing HID class/endpoint is present.
  # Existing actual generic code performs current-config lookup / class callbacks.
  c.uc.mem_write(CFG,bytes(32));c.uc.mem_write(CFG_DESC,bytes(16));c.uc.mem_write(CLASSNODE,bytes(32))
  c.put32(CFG+4,CFG_DESC);c.uc.mem_write(CFG_DESC+5,b'\x01')
  c.put32(CFG+0xc,CLASSNODE);c.put32(CLASSNODE+4,CTX)
  c.put32(CLASSNODE+0xc,1<<17) # one known ordinary IN descriptor endpoint
  c.put32(USBCTX+0x18,DRIVER)
  c.put32(USBCTX+0x60,CFG) # known high-speed config-list head, fixture only
  c.uc.mem_write(USBCTX+0x34,b'\x02')
  c.uc.mem_write(USBCTX+0x3c,b'\x01')
  c.uc.mem_write(USBCTX+0x70,b'\x03')
  # All physical controller, scheduling and lock boundaries explicitly stubbed.
  c.stub(0xe0be7de,effect=lambda a:events.append('lock') or 0)
  c.stub(0xe0bb5dc,effect=lambda a:events.append('unlock') or 0)
  def disable_ep(a):
   assert a.reg('r0')==DRIVER and a.reg('r1')==0x81
   assert a.u32(CLASSNODE+0xc)==(1<<17)
   events.append('endpoint_disable_boundary')
   return 0
  def dequeue_ep(a):
   assert a.reg('r0')==DRIVER and a.reg('r1')==0x81
   assert a.u32(CLASSNODE+0xc)==0
   events.append('endpoint_dequeue_boundary')
   return dequeue_status & 0xffffffff
  def all_disable(a):
   assert a.reg('r0')==DRIVER
   events.append('controller_disable_boundary')
   return 0
  def y(a):
   events.append('scheduler_yield_boundary')
   return 0
  c.stub(0xe0bfc7e,effect=disable_ep);c.stub(0xe0bfdba,effect=dequeue_ep)
  c.stub(0xe0bc150,effect=y);c.stub(0xe0bfe9a,effect=all_disable)
  def trace(u,pc,n,user):
   if pc==0xe0be98c:config_results.append(c.reg('r0'))
   if pc==APP_COMPLETE:app_callbacks.append('completion')
   if pc==0xe0bcfe6:events.append('ordinary_class_readiness_callback')
  c.add_hook(UC_HOOK_CODE,trace)
  r=c.run(STACK_DISABLE,USBCTX,count=3000)
  expected=['lock','endpoint_disable_boundary','endpoint_dequeue_boundary']
  if dequeue_status==0:expected.append('scheduler_yield_boundary')
  expected+=['ordinary_class_readiness_callback','controller_disable_boundary','unlock']
  assert events==expected,(events,expected)
  assert config_results==[dequeue_status & 0xffffffff]
  assert r==0 and c.byte(USBCTX+0x70)&2==0 and c.byte(USBCTX+0x3c)==0
  assert c.byte(APP_RECORD+0x5a)==0 and c.u32(DATA+0x10)&1==0
  assert bytes(c.uc.mem_read(Q,640))==old_ring and c.u32(BUSY)==1
  assert not descriptor_releases and not app_callbacks
  assert c.u32(DESC+0xc)==c.u32(DESC+0x14)==STABLE and bytes(c.uc.mem_read(STABLE,8))==p
  return dict(lower_dequeue_fixture_status=dequeue_status,actual_inner_config_set_return=dequeue_status,actual_outer_disable_return=r,
    events=events,ordinary_class_ready_false=True,software_config_zero=True,software_enabled_false=True,ep_active_bitmap_zero=True,
    ordinary_ring_unchanged=True,app_busy_still_one=True,descriptor_release_not_observed=True,ordinary_completion_not_observed=True,
    borrowed_pointer_and_bytes_unchanged=True,driver_and_scheduler_behavior_unknown=True)
if __name__=='__main__':
 print(json.dumps(dict(stock_sha256=sha256(F.read_bytes()).hexdigest(),scope='ordinary generic configuration reset and disable software only',physical_tested=False,model_only=True,device_access=False,native_groups=2,normal=run_one(0),generic_dequeue_failure=run_one(-5),explicit_stubs=['ordinary allocation and endpoint admission','ordinary descriptor final release','stack lock/unlock','UDC endpoint disable/dequeue','scheduler yield','UDC controller disable'],no_actual_cancellation_or_completion_simulated=True),indent=2))
