from pathlib import Path
import csv, json, math, sys, struct
HERE=Path(__file__).resolve().parent
R=HERE.parent
sys.path.insert(0,str(R/"W145-LAB"))
from audit import Arm,S,Image,MOTION_TCB,TIMER_IRQ,REPORT,SPI_LAUNCH,REPORT_DIV,DESC,CONF,FLAGS,WHEEL,PENDING_XY,q,w,pinned,install,sha,UC_HOOK_CODE
from ORCUS import mouse as M
from phase_usb_submit_lifecycle import Fixture,FIRST,Q
from phase_hid_record_init_candidate import SPECS

# Only ordinary in-memory CPU emulation, with endpoint hardware boundary stubbed.
# Existing historical logs are not extended or merged into another version.
PINS={
"W145-LAB/audit.py":"32f4c7486e81ab2dd1bb6c3297c1f2822edc5e032c8e4d1a2bd70fe8b095c0d5",
"W147-LAB/evidence.json":"9e19bfbd2da7743ff7028bb49a643ec2f94029b68a804d236be4465d299a7296",
"W69-SOF-PHASE-LAB/firmware.py":"3c4407c138c4b6638323bc12435f1aaf1c2657078a64290fb15b3d6f2995262f",
"W69-SOF-PHASE-LAB/live-20261227-120601.csv":"9d9524726c4e57d4069c6bd3873dff61b887362253fbae764dd466ad1f68cefe",
"W69-SOF-PHASE-LAB/pre-W70-20261227-120959.csv":"823c1671f0c0556727aaad8b1610a5fd3241ca4a6bd59b121b19f97997d09c6b",
"W99-PASSIVE-REARM-LAB/start_observer.py":"bf56d82d5b50758b284d18a059801632a3ff186ea23f3511180c52984f250ef5",
"../release/W99-BOUNDED-PASSIVE-SPI-WIRED/ring-rate-results.json":"a20cb27681d4f25c900a72751f100297a9b2005765bec3128db9796ea4830af9",
"../release/W99-BOUNDED-PASSIVE-SPI-WIRED/verification.json":"d7f876f010d93ef750d41fc27fe8f8957dc63a9c031c9899ba5359c13da9911d",
}
RATES={2:(500,1000,1,2),1:(1000,1000,1,1),32:(2000,500,2,1),64:(4000,250,4,1),128:(8000,115,8,1)}
DATA=0x23022000
assert SPECS["mouse"]["entry"]==0x23002a18

def historical():
 for p,h in PINS.items():assert sha(R/p)==h,p
 result=json.loads((R/"W147-LAB/evidence.json").read_text("utf-8-sig"))
 w99=result["bounded_device_runs"]["W99"]
 rr=json.loads((R/"../release/W99-BOUNDED-PASSIVE-SPI-WIRED/ring-rate-results.json").read_text("utf-8-sig"))
 assert [x for x in rr["native_rate"] if x["request_us"]==125]==[dict(request_us=125,compare=115,ticks=8)]
 assert rr["model_only"] and not rr["physical_tested"]
 src=(R/"W69-SOF-PHASE-LAB/firmware.py").read_text("utf-8-sig")
 assert "strd r6,r7,[r4,#20]" in src and "*inc(4)" in src and "*inc(16)" in src and "*inc(36)" in src
 src99=(R/"W99-PASSIVE-REARM-LAB/start_observer.py").read_text("utf-8-sig")
 assert "AFTER native START" in src99 and "0xe06dcb8" in src99
 pairs=[]
 for p in ("live-20261227-120601.csv","pre-W70-20261227-120959.csv"):
  rows=list(csv.DictReader((R/"W69-SOF-PHASE-LAB"/p).read_text("utf-8-sig").splitlines()))
  assert [x["page"] for x in rows]==["resources","stats","stats","resources"]
  def read(row):
   b=bytes.fromhex(row["report_hex"])
   assert len(b)==65 and b[:8]==bytes.fromhex("00a100003a019600") and b[8]==0x69 and b[13:17]==bytes.fromhex("48694501")
   return struct.unpack_from("<12I",b,17)
  x,y=map(read,rows[1:3])
  assert all(y[i]>=x[i] for i in (0,1,4,7,8,9))
  read_t=lambda b: ((b[6]&0xfffff)<<32)|b[5]
  ns=y[1]-x[1];dt=read_t(y)-read_t(x);motion=y[7]+y[8]-x[7]-x[8];sof=y[9]-x[9]
  assert ns>0 and dt>0 and sof>0 and y[4]-x[4]==ns and x[3]>>16==y[3]>>16!=65535
  pairs.append(dict(file=p,host_utc=[rows[1]["host_utc"],rows[2]["host_utc"]],
     sampled_callback_delta=ns*64,software_clock_delta_us=dt,callback_ordinal_mean_us=dt/(ns*64),
     total_qualified_motion_callback_delta=motion,software_sof_marker_delta=sof,motion_per_sof_marker=motion/sof,
     cumulative_age_at_first_and_second_last_us=[x[2]&65535,y[2]&65535],
     baseline_and_final_min_us=[x[2]>>16,y[2]>>16],baseline_and_final_max_us=[x[3]&65535,y[3]&65535],
     baseline_and_final_rejects=[x[3]>>16,y[3]>>16],cumulative_phase_bins=[x[11],y[11]],
     baseline_timestamp_may_belong_to_rejected_sample=True,not_paired_sof_period_or_endpoint_completion=True))
 return dict(w69_actual_pairs=pairs,w99_prior_native_rate=rr["native_rate"],
             w99_existing_evidence=w99,w99_correlated_usb_or_rf_completion=False,
             w134_installed_snapshot_only=True)

def normal_rate(image):
 records=[]
 for radio in (0,1):
  for code,(hz,compare,maint,divider) in RATES.items():
   with Arm(image,layout=S.LAYOUT) as m:
    install(m,image,0xe0728c4)
    m.uc.mem_map(0x5f9a2000,4096);m.put32(0x5f9a2540,1000)
    for p in (0xe080314,0xe07022c,0xe088830,0xe06d678,M.SCHEDULE_SAVE,0xe070b80,0xe06ff90):m.stub(p,value=0)
    m.uc.mem_write(0x2300e70d,bytes([not radio]));m.uc.mem_write(0x2300e70c,bytes([radio]))
    m.uc.mem_write(M.SETTINGS+4,b"\0")
    def cmd(group,op,payload,length=None):
     p=bytearray(64);p[0]=0xa0;p[2]=2;p[3:6]=bytes([len(payload) if length is None else length,group,op]);p[6:6+len(payload)]=bytes(payload)
     m.uc.mem_write(M.PACKET,bytes(p));m.run(M.GROUP1 if group else 0xe071fe8)
     r=bytes(m.uc.mem_read(M.PACKET,64));return r[6:6+r[3]]
    assert cmd(1,0,(2,code))==bytes([2,code]);assert cmd(1,0x80,(2,),2)==bytes([2,code]);assert cmd(0,5,(2,))==bytes([2])
    for off in (7,0xb,0xf,0x3b):
     p=image.u32(DESC+off)&~1
     if p:m.stub(p,value=0)
    m.run(0xe0704d8)
    assert (m.u32(0x5f9a2540),m.byte(M.TICKS),m.byte(REPORT_DIV))==(compare,maint,divider)
    counts=[0,0]
    for a,v in ((0xe087d88,0),(0xe06dc34,1),(0xe06c2c8,0),(0xe075858,0),(0xe075398,0)):m.stub(a,value=v)
    m.stub(0xe0692dc,effect=lambda c:counts.__setitem__(1,counts[1]+1)or 0)
    m.stub(SPI_LAUNCH,effect=lambda c:counts.__setitem__(0,counts[0]+1)or 0)
    m.uc.mem_write(0x2300f382,b"\1");m.uc.mem_write(0x2300f377,b"\7");m.uc.mem_write(0x2300f375,b"\0")
    m.put32(0x2300df78,0);m.put32(0x2300df80,0)
    for i in range(16):m.put32(0x5f9a2140,1);m.run(TIMER_IRQ)
    assert counts==[16//divider,16//maint],counts
    records.append(dict(connection_fixture="wireless" if radio else "wired",profile_rate=hz,
     native_timer_compare=compare,report_divider=divider,maintenance_threshold=maint,virtual_timer_events=16,
     launch_attempts=counts[0],maintenance_invocations=counts[1]))
 return records

def producer_templates(image):
 templates={}
 for wheel in (-2,-1,0,1,2):
  with Arm(image,layout=S.LAYOUT) as m:
   install(m,image,0xe0728c4);m.stubs.pop(0xe07f190,None)
   m.ends.add(0xe07f1f4);m.run(0xe07f190,0xe089fa7);m.ends.remove(0xe07f1f4)
   w.configure(m,0,0,8);m.ends.add(0xe07f216);m.run(0xe07f212);m.ends.remove(0xe07f216)
   for a in (0xe068c0c,0xe06a0a4,0xe06a0dc,0xe06ffc8):m.stub(a,value=0)
   for lit,val in ((0xe068c14,0),(0xe072d44,0),(0xe072c3c,1)):m.uc.mem_write(image.u32(lit),bytes([val]))
   for p,v in ((0x2300e70d,1),(0x2300e6fd,2),(WHEEL,wheel&255),(0x2300e2ac,0),(0x2300e1bb,1)):m.uc.mem_write(p,bytes([v]))
   m.put32(FLAGS,2 if wheel else 0);m.put32(PENDING_XY,0);m.put32(0x2300d2d0,0);m.put32(0x2300bb8c,0)
   obs=[];m.stub(0xe07ea68,value=0x23022080)
   def post(c):
    a=c.reg("r1");assert c.byte(a+4)==8 and c.byte(a+5)==3
    obs.append(bytes(c.uc.mem_read(a+6,8)));return 0
   m.stub(0xe0857d0,effect=post)
   q.produce(m,b"\xa0\xb7"+struct.pack("<hh",5,-3));m.run(q.THREAD)
   assert obs==[struct.pack("<BbhhBB",0,wheel,5,-3,0,0)] and m.u32(CONF+4)==DESC
   templates[wheel]=obs[0]
 return templates

def depth(m):
 a,b,w,r,cap,limit=m.uc.mem_read(Q,6)
 assert 0<=w<cap and 0<=r<cap and cap==25
 return cap if a else 0 if b else (w-r)%cap

class Consumer:
 def __init__(self,m,templates,start):
  self.m=m;self.templates=templates;self.f=Fixture(m);self.f.reset(0,0,2,start,1)
  self.ret=[];self.freed=[];self.sums=[0,0,0];self.reports=0
  m.uc.mem_write(M.TICKS,b"\x08");m.uc.mem_write(0x2300e1f7,b"\0");m.stub(0xe06ffc8,value=0)
  m.stub(0x23006880,value=DATA)
  m.stub(0x230069c8,effect=lambda c:self.freed.append(c.reg("r0"))or 0)
  m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:self.ret.append(m.reg("r0")),begin=0x23002cf0,end=0x23002cf0)
 def publish(self,wheel):
  m=self.m
  m.uc.mem_write(DATA,bytes(4)+bytes([8,3])+self.templates[wheel])
  m.ends.add(0x23002cf6);m.run(0x23002cbc);m.ends.remove(0x23002cf6)
  assert self.ret[-1]==1 and self.freed[-1]==DATA
 def service(self):
  if self.f.pending:
   data=self.f.pending[0][1]
   for j,v in enumerate(struct.unpack_from("<bhh",data,1)):self.sums[j]+=v
   self.reports+=1;self.f.consume()
  elif depth(self.m):self.m.run(FIRST)
 def drain(self):
  n=0
  while depth(self.m) or self.f.pending:
   self.service();n+=1;assert n<=27

def full_ring(image,templates):
 records=[]
 for start in (0,24):
  for old,new in ((1,-2),(-1,2),(0,2),(0,-2),(1,1),(-1,-1),(1,0)):
   with Arm(image,layout=S.LAYOUT) as m:
    c=Consumer(m,templates,start);assert depth(m)==0
    for i in range(25):c.publish(old)
    assert depth(m)==25;c.publish(new);assert depth(m)==25
    c.drain();assert len(c.ret)==len(c.freed)==26 and c.reports==25
    assert c.sums==[25*old,130,-78]
    records.append(dict(initial_ring_slot=start,initial_wheel_each=old,incoming_wheel=new,
     native_post_results=len(c.ret),native_message_releases=len(c.freed),simulated_completed_reports=c.reports,
     expected_sum_wheel_xy=[25*old+new,130,-78],observed_sum_wheel_xy=c.sums,
     dropped_signed_wheel=new))
 return records

def schedule(image,templates,period,before,wheel):
 with Arm(image,layout=S.LAYOUT) as m:
  c=Consumer(m,templates,24);next_usb=125
  source=0;merged=0;full=None;firstmerge=None;maxdepth=0;merge_phase=[0]*10
  for idx,t in enumerate(range(0,100000,period)):
   while next_usb<t or (before and next_usb==t):c.service();next_usb+=125
   n=depth(m);c.publish(wheel);source+=1
   if n==25:
    merged+=1;merge_phase[idx%10]+=1
    if firstmerge is None:firstmerge=t
   n=depth(m);maxdepth=max(maxdepth,n)
   if n==25 and full is None:full=t
   if not c.f.pending:m.run(FIRST)
   while next_usb<=t:c.service();next_usb+=125
  c.drain()
  assert c.sums==[(source-merged)*wheel,source*5,-source*3]
  assert len(c.ret)==len(c.freed)==source
  if period==115:assert source==870 and merged==46 and maxdepth==25 and full==33120
  else:assert period==125 and source==800 and merged==0
  return dict(production_period_us=period,completion_opportunity_us=125,
   tie_order="service_first" if before else "producer_first",constant_wheel_per_record=wheel,window_us=100000,
   producer_records=source,first_full_us=full,first_merge_us=firstmerge,max_ring_depth=maxdepth,full_merge_count=merged,
   merge_count_by_production_ordinal_mod10=merge_phase,expected_sum_wheel_xy=[source*wheel,source*5,source*-3],
   model_drained_sum_wheel_xy=c.sums,physical_measurement=False)

def main():
 historical_data=historical()
 im,stock=pinned()
 regions=((0xe0704d8,0x220),(0xe06de64,0x30),(TIMER_IRQ,0x7e),(REPORT,0x1bc),
          (DESC,0x53),(S.flash_source(0x23002bb2),0x5c),(S.flash_source(0x23002cbc),0x3a))
 eq=[dict(base=hex(a),length=n,identical=im.get(a,n)==stock.get(a,n))for a,n in regions]
 assert all(x["identical"] for x in eq)
 rr={};full={};tt={}
 for name,img in (("stock",stock),("W134",im)):
  rr[name]=normal_rate(img);tt[name]=producer_templates(img);full[name]=full_ring(img,tt[name])
 assert rr["stock"]==rr["W134"] and full["stock"]==full["W134"] and tt["stock"]==tt["W134"]
 sims=[schedule(im,tt["W134"],period,before,wheel)for period in (115,125)for before in (True,False)for wheel in (-1,1)]
 cycle=math.lcm(115,125);assert cycle==2875
 times=[t%115 for t in range(0,cycle,125)]
 assert len(set(times))==23
 ideal=dict(source_period_us=115,service_period_us=125,cycle_us=cycle,producer_events=25,service_opportunities=23,
            excess_if_one_per_event=2,phase_age_positions_us=sorted(times),not_device_measurement=True)
 result=dict(physical_device_access=False,firmware_changed=False,physical_mmio_access=False,
  existing_device_logs=historical_data,native_identical_ordinary_regions=eq,
  offline_rate_cases=rr,native_timer_event_replays=320,
  native_worker_message_templates={name:{k:v.hex()for k,v in t.items()}for name,t in tt.items()},
  offline_full_ring_cases=full,ideal_timing_math=ideal,offline_conditional_schedule=sims,
  evidence_limits=["No live W134 queue-depth or endpoint interval trace",
    "SW markers do not establish physical sensor exposures, RF phase or USB completion",
    "Offline timer events and USB service opportunities are supplied by fixture, not measured",
    "Native worker and consumer boundaries emulated; real OS scheduling and hardware not emulated.",
    "No sensor or normal cadence change is recommended without measured end-to-end evidence."])
 print(json.dumps(result,ensure_ascii=True,indent=2))
if __name__=="__main__":main()



