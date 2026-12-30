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
from unicorn import UC_HOOK_MEM_WRITE
DIV=0x23004445;PERIOD=0x2300456e;APPLY=0x230029ac;DECODE=0xe0b2b78;ROUTE=0x23001cd4
ALT_TICK=0x23008b7e;ALT_COUNT=0x23008b7f;ALT_RD=0x23008b80;ALT_WR=0x23008b81;ALT_SERVICE=0x23001d5c
STABLE=0x23006b10
EXPECTED={1:(8,8,[250,500]),16:(8,8,[250,500]),32:(4,4,[250,500]),64:(2,2,[250,500]),128:(1,0,[125,250])}
def report(button,wheel,x,y):return pack('<BbhhBB',button,wheel,x,y,0,0)
def known_snapshot(c):
 return (bytes(c.uc.mem_read(Q,640)),bytes(c.uc.mem_read(ALT_TICK,132)),c.u32(BUSY),c.byte(FLAG),bytes(c.uc.mem_read(STABLE,8)))
def apply(c,code):
 assert code in EXPECTED
 pre=known_snapshot(c);writes=[]
 def write(u,a,p,n,v,d):
  assert 0x23000000<=p and p+n<=0x23040000
  writes.append((p,n))
 h=c.uc.hook_add(UC_HOOK_MEM_WRITE,write)
 try:
  # Normalized already-accepted local setting boundary; no command/payload path.
  c.uc.mem_write(RATE,bytes([code]));c.run(APPLY,code)
 finally:c.uc.hook_del(h)
 assert c.byte(RATE)==code and known_snapshot(c)==pre,(code,'ordinary state changed')
 p=list(unpack('<HH',bytes(c.uc.mem_read(PERIOD,4))))
 div=c.byte(DIV);srv=c.run(DECODE);alt=bool(c.run(ROUTE))
 assert (div,srv,p)==EXPECTED[code] and alt==(code!=128)
 return dict(code=code,existing_config_divider=div,ordinary_service_divisor=srv,software_period_pair=p,
             ordinary_alternate_route=alt,known_queue_tick_busy_buffer_unchanged=True,ram_write_count=len(writes),device_io=False)
def setup(c):
 attempts=[];accepted=[];valid=[True];freed=[];routes=[]
 def usb(a):
  p=bytes(a.uc.mem_read(a.reg('r2'),8));attempts.append(p)
  if not valid[0]:return 0xfffffff0
  accepted.append(p);return 0
 def free(a):
  assert a.reg('r0')==MSG;freed.append(MSG);c.ends.add(WAIT);return 0
 def trace(u,pc,n,d):
  if pc==0x23001ce2:routes.append('alternate')
  elif pc==0x230018bc:routes.append('ring2')
 c.add_hook(UC_HOOK_CODE,trace)
 c.stub(0x230039a0,effect=usb)
 c.stub(0x23003980,value=0);c.stub(0x23003960,value=MSG);c.stub(0x23003970,effect=free)
 c.run(0xe0b2b28,2);c.run(0xe0b2b28,4);c.put32(BUSY,0);c.uc.mem_write(FLAG,b'\0');c.uc.mem_write(ALT_TICK,bytes(132))
 return attempts,accepted,valid,freed,routes
def deliver(c,p):
 c.uc.mem_write(MSG,bytes(4)+bytes([8,2])+p)
 c.run(MAIN);assert c.reg('pc')==WAIT;c.ends.clear()
def pending_worker(c):
 c.setreg('r6',PEEK);c.ends.add(WAIT);c.run(FIRST);assert c.reg('pc')==WAIT;c.ends.clear()
def complete(c):
 assert c.u32(BUSY)==1
 c.run(DONE)
def tick(c):
 c.run(ALT_SERVICE)
def healthy():
 with Arm(IM,layout=L) as c:
  tries,got,valid,freed,routes=setup(c);r0=apply(c,128)
  a,b,z=report(1,0,11,-2),report(1,1,7,-3),report(0,-1,2,5)
  deliver(c,a);deliver(c,b);assert got==[a] and c.u32(BUSY)==1
  r1=apply(c,64)
  ring=bytes(c.uc.mem_read(Q,640));deliver(c,z);assert c.byte(ALT_COUNT)==1 and got==[a] and bytes(c.uc.mem_read(Q,640))==ring
  complete(c);assert got==[a,b];complete(c);assert c.u32(BUSY)==0
  tick(c);assert got==[a,b];tick(c);assert got==[a,b,z];complete(c)
  assert c.u32(BUSY)==0 and c.byte(Q+1)==1 and c.byte(ALT_COUNT)==0 and routes==['ring2','ring2','alternate'] and len(freed)==3
  return dict(case='accepted_8k_backlog_then_4k',apply=[r0,r1],ordinary_routes=routes,accepted_order=['A','B','C'],final_button=got[-1][0],conditional_service_order=True)
def overtake():
 with Arm(IM,layout=L) as c:
  tries,got,valid,freed,routes=setup(c);r0=apply(c,128)
  a,z=report(1,1,11,-7),report(0,-1,3,5)
  valid[0]=False;deliver(c,a)
  assert tries==[a] and not got and c.u32(BUSY)==0 and c.byte(Q+1)==0
  ring=bytes(c.uc.mem_read(Q,640));r1=apply(c,64)
  deliver(c,z);assert tries==[a,a] and not got and c.byte(ALT_COUNT)==1 and c.u32(BUSY)==0 and bytes(c.uc.mem_read(Q,640))==ring
  # Explicitly model a definite pre-acceptance refusal becoming ready later;
  # no physical scheduling or rejected-driver return is inferred.
  valid[0]=True
  tick(c);tick(c)
  assert got==[z] and c.byte(FLAG)==1 and bytes(c.uc.mem_read(Q,640))==ring
  complete(c);assert c.u32(BUSY)==0 and bytes(c.uc.mem_read(Q,640))==ring
  pending_worker(c);assert got==[z,a];complete(c);assert c.byte(Q+1)==1
  assert routes==['ring2','alternate'] and len(freed)==2
  return dict(case='8k_to_4k_with_old_ring2_not_accepted',apply=[r0,r1],ordinary_routes=routes,
     accepted_order=['C','A'],chronological_source_order=['A','C'],old_A_not_accepted_before_transition=True,
     final_button=got[-1][0],expected_final_button=z[0],physical_reachability_proven=False)
def upshift():
 with Arm(IM,layout=L) as c:
  tries,got,valid,freed,routes=setup(c);r0=apply(c,64)
  a,b,z=report(1,1,5,-3),report(1,0,3,-4),report(0,0,11,8)
  deliver(c,a);deliver(c,b);assert not got and c.byte(ALT_COUNT)==2
  alt=bytes(c.uc.mem_read(ALT_TICK,132));r1=apply(c,128)
  deliver(c,z);assert got==[z] and bytes(c.uc.mem_read(ALT_TICK,132))==alt
  complete(c);assert c.u32(BUSY)==0 and c.byte(Q+1)==1 and c.byte(ALT_COUNT)==2
  return dict(case='4k_to_8k_before_alternate_service',apply=[r0,r1],ordinary_routes=routes,accepted_order=['C'],older_alternate_reports_still_pending=2,
      cleanup_callback_deliberately_not_repeated=True,physical_reachability_proven=False)
def phase(old,new,pre_ticks,after_ticks):
 with Arm(IM,layout=L) as c:
  tries,got,valid,freed,routes=setup(c);r0=apply(c,old)
  a=report(1,0,5,-3);deliver(c,a);assert c.byte(ALT_COUNT)==1
  for _ in range(pre_ticks):tick(c)
  assert not got and c.byte(ALT_TICK)==pre_ticks
  r1=apply(c,new);assert c.byte(ALT_TICK)==pre_ticks
  until=None
  for k in range(1,after_ticks+1):
   tick(c)
   if got:
    until=k;break
  assert until==after_ticks and got==[a] and c.byte(ALT_TICK)==0
  complete(c);assert c.u32(BUSY)==0 and c.byte(ALT_COUNT)==0
  return dict(case='software_tick_carry',old_code=old,new_code=new,old_partial_ticks=pre_ticks,new_ticks_until_first_accepted=until,
     full_new_divisor=EXPECTED[new][1],apply=[r0,r1],physical_latency_tested=False)
def matrix():
 with Arm(IM,layout=L) as c:
  setup(c)
  return [apply(c,code) for code in EXPECTED]
def static_boundary():
 # Only inspect the known normalized ordinary-rate write and the immediately
 # subsequent ordinary apply call. Do not inspect any caller/payload decoding.
 from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
 cs=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 found=[]
 with Arm(IM,layout=L) as c:
  for addr in (0x23002d88,0x23002f3c):
   rows=list(cs.disasm(bytes(c.uc.mem_read(addr,8)),addr))
   assert [i.mnemonic for i in rows]==["ldr","strb","bl"],rows
   assert rows[1].op_str=="r0, [r3]" and rows[2].op_str=="#0x230029ac"
   disp=int(rows[0].op_str.split("#")[1].split("]")[0],0)
   assert c.u32(((addr+4)&~3)+disp)==RATE
   found.append(dict(normalized_rate_write=hex(rows[1].address),known_apply_call=hex(rows[2].address),caller_or_payload_unexamined=True))
 return found
def ui_record():
 f=ROOT/"control-studio-v3/NativeProtocol.cs"
 rows=f.read_text(encoding="utf-8-sig").splitlines()
 # Read only ordinary option arrays/alias/admissible wireless values.
 terms=["NativeRates={500,1000,2000,4000,8000}","NativeRateCodes={2,1,32,64,128}","if(code==16)return 1000;","(!ViaReceiver || value!=500)"]
 anchors=[]
 for q in terms:
  found=[i+1 for i,r in enumerate(rows) if q in r]
  assert found,q
  anchors.append(found)
 return dict(path=str(f.relative_to(ROOT)),lines=anchors,wireless_user_choices_hz=[1000,2000,4000,8000],
   declared_code_mapping={"1000":1,"2000":32,"4000":64,"8000":128},alias_read_16_hz=1000,
   receiver_ui_to_active_setting_end_to_end_verified=False)
if __name__=="__main__":
 print(json.dumps(dict(stock_sha256=sha256(F.read_bytes()).hexdigest(),model_only=True,physical_tested=False,device_access=False,
   normalized_boundary_static=static_boundary(),public_project_ui_record=ui_record(),rate_matrix=matrix(),
   transitions=[healthy(),overtake(),upshift(),phase(64,16,1,7),phase(16,64,5,1)]),indent=2))
