from pathlib import Path
import json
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
def report(b,w,x,y):return pack('<BbhhBB',b,w,x,y,0,0)
def one(depth,start,wheel):
 with Arm(IM,layout=L) as c:
  offers=[]; released=[]; notices=[]; adapter=[]; waits=[]; case=[]
  def endpoint(cpu):
   assert cpu.reg('r1')==8
   offers.append(bytes(cpu.uc.mem_read(cpu.reg('r2'),8))); return 0
  def free(cpu):
   released.append(cpu.reg('r0')); c.ends.add(WAIT);return 0
  def fifo(cpu):
   waits.append((cpu.reg('r2'),cpu.reg('r3')));return MSG
  def trace(u,pc,n,d):
   if pc==0x23001a8c: adapter.append(c.reg('r0'))
  c.add_hook(UC_HOOK_CODE,trace)
  c.stub(0x230039a0,effect=endpoint);c.stub(0x23003980,effect=lambda cpu:notices.append(1) or 0)
  c.stub(0x23003960,effect=fifo);c.stub(0x23003970,effect=free)
  c.uc.mem_write(RATE,b'\x80'); assert c.run(0xe0b2b78)==0 # 8K inline ring path
  c.run(0xe0b2b28,2); c.run(0xe0b2b28,4); c.uc.mem_write(Q+2,bytes([start,start]))
  c.put32(BUSY,0); c.uc.mem_write(FLAG,b'\0')
  intended=[report(1,0,i+1,-i-1) for i in range(depth)]; release=report(0,wheel,77,-48)
  for payload in intended:
   c.uc.mem_write(INPUT,payload);assert c.run(0x230018bc,2,INPUT,8)==1
  c.setreg('r6',PEEK);c.ends.add(0x23001a3e);c.run(FIRST);c.ends.clear()
  assert c.u32(BUSY)==1 and offers==[intended[0]]
  c.uc.mem_write(MSG,bytes(4)+bytes([8,2])+release)
  c.run(MAIN)
  assert c.reg('pc')==WAIT and released==[MSG] and waits==[(0xffffffff,0xffffffff)]
  assert adapter==[int(depth<25)],adapter
  c.ends.clear()
  for j in range(26):
   if not c.u32(BUSY):break
   c.run(DONE)
  assert c.u32(BUSY)==0 and c.byte(Q+1)==1
  expected=intended+[release] if depth<25 else intended
  assert offers==expected,(depth,start,wheel)
  values=[unpack('<BbhhBB',p) for p in offers]
  observed=dict(depth=depth,start=start,wheel=wheel,ordinary_offer_count=len(offers),final_button=values[-1][0],
              observed_wheel=sum(x[1] for x in values),expected_wheel=wheel,
              observed_xy=[sum(x[k] for x in values) for k in (2,3)],expected_xy=[sum(unpack('<BbhhBB',p)[k] for p in intended+[release]) for k in (2,3)],
              worker_release_count=len(released),adapter_result=adapter[0])
  # Positive control: a genuinely later neutral report can restore button
  # state, but cannot reconstruct the lost wheel or relative XY.
  if depth==25:
   before=len(offers);neutral=report(0,0,0,0)
   c.uc.mem_write(MSG,bytes(4)+bytes([8,2])+neutral)
   c.run(MAIN);assert c.reg('pc')==WAIT and adapter==[0,1]
   c.ends.clear(); assert c.u32(BUSY)==1 and offers[before:]==[neutral]
   c.run(DONE);assert c.u32(BUSY)==0 and c.byte(Q+1)==1
   observed["later_neutral_restored_button"]=offers[-1][0]==0
   observed["lost_wheel_not_recovered"]=sum(unpack('<BbhhBB',p)[1] for p in offers)==0
  return observed

def direct_flag_control():
 # Existing stock receiver has a separate direct-completion flag; model one
 # previously accepted direct transfer plus one pending normal motion head.
 # This is not a proof of all real direct-transfer origins.
 with Arm(IM,layout=L) as c:
  offers=[]
  c.stub(0x23003980,value=0)
  c.stub(0x230039a0,effect=lambda a:offers.append(bytes(a.uc.mem_read(a.reg('r2'),8))) or 0)
  c.run(0xe0b2b28,2);c.run(0xe0b2b28,4)
  p=report(1,1,5,-3);c.uc.mem_write(INPUT,p)
  assert c.run(0x230018bc,2,INPUT,8)==1
  ring=bytes(c.uc.mem_read(Q,640));c.put32(BUSY,1);c.uc.mem_write(FLAG,b'\x01')
  c.run(DONE)
  assert c.u32(BUSY)==0 and c.byte(FLAG)==0 and bytes(c.uc.mem_read(Q,640))==ring and not offers
  c.uc.mem_write(FLAG,b'\x00')
  c.setreg('r6',PEEK);c.ends.add(0x23001a3e);c.run(FIRST);c.ends.clear()
  assert offers==[p];c.run(DONE);assert c.byte(Q+1)==1 and c.u32(BUSY)==0
  return dict(direct_completion_did_not_retire_ring=True,later_worker_submitted_retained_head=True,conditional_virtual_state=True)

if __name__=="__main__":
 print(json.dumps(dict(model_only=True,physical_tested=False,stock_cpurad_sha256=sha256(F.read_bytes()).hexdigest(),
     scope="ordinary accepted report after receive, no device or firmware output",
     full_queue_cases=[one(d,s,w) for d in (24,25) for s in (0,24) for w in (-1,1)],
     direct_completion_control=direct_flag_control()),indent=2))
