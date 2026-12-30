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
SOF=0xe0b35a8; SOF_CUT=0xe0b35b2; FIRST_CALLBACK=0xe0c2970
ALT_PUSH=0x23001ce2; ALT_COUNT=0x23008b7f; ALT_RD=0x23008b80; ALT_WR=0x23008b81; ALT_TICK=0x23008b7e
APP_COMPLETE=0xe0bd040; DESC=0x23022500; DRIVER=0x23022600
STABLE=0x23006b10; DROP=0x23008b10 # stock alternate-ring overflow counter
def payload(b,w,x,y):return pack('<BbhhBB',b,w,x,y,0,0)
def seed(c):
 assert c.u32(APP_RECORD)==CLASS and c.u32(CTX+0x10)==CLASS
 assert c.u32(TABLE)==0xe0bcfe7 and c.u32(TABLE+0x18)==APP_COMPLETE|1 and c.u32(TABLE+0x20)==SOF|1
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
def lifecycle():
 with Arm(IM,layout=L) as c:
  seed(c);enable(c);old_cb=c.u32(DATA+4)
  assert c.run(REGISTER,CLASS,DESCRIPTOR,0x5b,TABLE)==0xffffff88 and c.u32(DATA+4)==old_cb
  offer(c,payload(1,1,5,-3));c.put32(BUSY,1)
  pending=bytes(c.uc.mem_read(Q,640))
  disable(c);assert bytes(c.uc.mem_read(Q,640))==pending and c.u32(BUSY)==1
  enable(c);assert bytes(c.uc.mem_read(Q,640))==pending and c.u32(BUSY)==1
  c.run(0xe0bcf8a);assert all(c.byte(0x23006b18+n*640+1)==1 for n in range(6))
  return dict(actual_registration=True,active_registration_refused=True,ordinary_readiness_flag_follows_enable_disable=True,
   class_readiness_callbacks_preserve_pending_ring_and_busy=True,explicit_startup_ring_reset_clears_six_ring_metadata=True,
   physical_disconnect_or_sleep_tested=False)
def completion(status):
 with Arm(IM,layout=L) as c:
  seed(c);enable(c);sent=[];callbacks=[]
  c.stub(0x230039a0,effect=lambda a:sent.append(bytes(a.uc.mem_read(a.reg('r2'),8))) or 0)
  def observe(u,pc,n,x):
   if pc==APP_COMPLETE:callbacks.append([hex(c.reg('r0')),hex(c.reg('r1'))])
  c.add_hook(UC_HOOK_CODE,observe)
  a=payload(1,1,5,-3);b=payload(0,-1,8,2);offer(c,a);offer(c,b);worker(c)
  assert sent==[a] and c.u32(BUSY)==1
  c0=c.byte(Q+3);done(c,status)
  assert sent==[a,b] and c.u32(BUSY)==1 and c.byte(Q+3)==(c0+1)%25
  done(c,0);assert c.u32(BUSY)==0 and c.byte(Q+1)==1 and len(callbacks)==2
  assert callbacks==[[hex(CLASS),hex(STABLE)]]*2,callbacks
  return dict(injected_class_completion_status=status,ordinary_callback_args=callbacks[0],ordinary_callback_called=True,retired_head=True,next_report_offered=True,physical_delivery_known=False)
def alternate():
 with Arm(IM,layout=L) as c:
  seed(c);enable(c);divider={}
  for val in (0,1,2,3,4,5,6,7,8,16,32,64,128):
   c.uc.mem_write(RATE,bytes([val]));divider[str(val)]=c.run(0xe0b2b78)
  assert divider['128']==0 and divider['64']==2
  # Known ordinary 8K queue optionally still pending; fixture for mixed-rate transition.
  a=payload(1,0,3,-4);offer(c,a);ring=bytes(c.uc.mem_read(Q,640))
  c.uc.mem_write(RATE,b'\x40');drop0=int.from_bytes(c.uc.mem_read(DROP,2),'little')
  xs=[payload(i%2,0,i,-i) for i in range(17)]
  for p in xs:c.uc.mem_write(INPUT,p);c.run(ALT_PUSH,INPUT)
  assert c.byte(ALT_COUNT)==16 and c.byte(ALT_RD)==1 and c.byte(ALT_WR)==1
  assert int.from_bytes(c.uc.mem_read(DROP,2),'little')==(drop0+1)%65536
  sent=[];calls=[]
  c.stub(FIRST_CALLBACK,effect=lambda a:calls.append('preceding_callback_stub') or 0)
  c.stub(0x230039a0,effect=lambda a:sent.append(bytes(a.uc.mem_read(a.reg('r2'),8))) or 0)
  def sof():
   c.ends.add(SOF_CUT);c.run(SOF);assert c.reg('pc')==SOF_CUT;c.ends.clear()
  sof();assert not sent
  sof();assert sent==[xs[1]] and c.byte(ALT_COUNT)==15 and c.u32(BUSY)==1 and c.byte(FLAG)==1
  done(c,0);assert c.u32(BUSY)==0 and c.byte(FLAG)==0 and bytes(c.uc.mem_read(Q,640))==ring
  c.uc.mem_write(RATE,b'\x80');sof()
  assert c.byte(ALT_COUNT)==0 and c.byte(ALT_RD)==c.byte(ALT_WR) and bytes(c.uc.mem_read(Q,640))==ring and sent==[xs[1]]
  return dict(native_rate_code_divisors=divider,alternate_queue_capacity=16,overflow_oldest_retired=1,ordinary_drop_counter_increment=1,divider2_sof_first_no_send_second_one=True,
   first_direct_payload_is_second_oldest=True,direct_completion_did_not_pop_ring2=True,rate128_callback_dropped_remaining_alternate_count=15,
   ring2_preserved_during_alternate_callback=True,physical_rate_transition_tested=False)
if __name__=='__main__':
 print(json.dumps(dict(stock_sha256=sha256(F.read_bytes()).hexdigest(),physical_tested=False,model_only=True,device_access=False,native_groups=5,lifecycle=lifecycle(),completion=[completion(s) for s in (0,-5,-1)],alternate=alternate()),indent=2))
