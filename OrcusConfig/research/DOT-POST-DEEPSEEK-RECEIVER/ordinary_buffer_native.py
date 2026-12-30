from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[2] if '__file__' in globals() and not str(__file__).startswith('<') else Path.cwd()
sys.path.insert(0,str(ROOT/'research/STOCK-FUNCTION-MAP-RECEIVER'))
# Existing locally reviewed fixture module, not DeepSeek executable code.
from rate_lifecycle_native import Arm,IM,L,F,seed,enable,offer,worker,payload,CLASS,CTX,DESC,STABLE,BUSY,Q,CLASS_DONE,APP_COMPLETE
from hashlib import sha256
from struct import unpack
from unicorn import UC_HOOK_CODE
def run():
 with Arm(IM,layout=L) as c:
  seed(c);enable(c)
  allocated=[];enqueued=[];released=[];callbacks=[]
  data=payload(1,-1,13,-8)
  # Allocation boundary returns one valid empty software descriptor; no
  # controller or driver is executed in this virtual ordinary report test.
  def allocate(cpu):
   assert cpu.reg('r1')==0
   allocated.append(cpu.reg('r0'))
   cpu.uc.mem_write(DESC,bytes(32));cpu.uc.mem_write(DESC+8,b'\x01')
   return DESC
  def enqueue(cpu):
   d=cpu.reg('r1')
   assert d==DESC
   assert cpu.u32(d+0xc)==cpu.u32(d+0x14)==STABLE
   assert unpack('<HH',bytes(cpu.uc.mem_read(d+0x10,4)))==(8,8)
   assert cpu.byte(d+9)==1 and cpu.byte(d+8)==1 and cpu.byte(d+0x18)==0x81
   assert bytes(cpu.uc.mem_read(STABLE,8))==data
   enqueued.append(d)
   return 0
  def release(cpu):
   released.append(cpu.reg('r1'))
   return 0
  def trace(u,pc,n,user):
   if pc==APP_COMPLETE:callbacks.append([hex(c.reg('r0')),hex(c.reg('r1'))])
  c.stub(0xe0b5d44,effect=allocate)
  c.stub(0xe0bf584,effect=enqueue)
  c.stub(0xe0bf5b4,effect=release)
  c.add_hook(UC_HOOK_CODE,trace)
  offer(c,data);worker(c)
  assert c.u32(BUSY)==1 and len(allocated)==1 and enqueued==[DESC]
  assert c.u32(DESC+0xc)==c.u32(DESC+0x14)==STABLE
  assert bytes(c.uc.mem_read(STABLE,8))==data
  c.run(CLASS_DONE,CTX,DESC,0)
  assert released==[DESC] and callbacks==[[hex(CLASS),hex(STABLE)]]
  assert c.u32(BUSY)==0 and c.byte(Q+1)==1
  assert bytes(c.uc.mem_read(STABLE,8))==data
  return dict(model_only=True,physical_tested=False,stock_sha256=sha256(F.read_bytes()).hexdigest(),device_access=False,native_groups=1,scope="ordinary accepted local report to normal USB external-buffer descriptor and completion",
    allocation_requests_data_size=0,external_flag=1,view_data_pointer_same_as_app_stable=True,view_base_pointer_same_as_app_stable=True,view_length=8,view_capacity=8,descriptor_enqueued_count=len(enqueued),descriptor_released_count=len(released),ordinary_completion_callback_same_stable_pointer=True,normal_ring_retired=True,ordinary_stable_payload_unchanged=True,
    allocation_stub=True,enqueue_stub=True,completed_descriptor_release_stub=True,physical_delivery_unknown=True)
if __name__=='__main__':
 print(json.dumps(run(),indent=2))
