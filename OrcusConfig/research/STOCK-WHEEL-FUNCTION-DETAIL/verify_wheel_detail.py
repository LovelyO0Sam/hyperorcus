"""Original ordinary encoder phase recognition and signed wheel path.
Synthetic logical observations only; omit the two existing peripheral reads
inside virtual CPU, no MMIO page mapped or real operation. Internal profile
mode/thresholds are fixtures, not an asserted supported user configuration.
"""
from pathlib import Path
import sys,json,itertools,hashlib,struct
HERE=Path(__file__).resolve().parent;R=HERE.parent
sys.path.insert(0,str(R/'W158-LAB'));sys.path.insert(0,str(R/'STOCK-MOUSE-FUNCTION-DETAIL'));sys.path.insert(0,str(R/'W139-LAB'))
from audit158 import Arm,S,pinned
from verify_detail import DPI,M,CONF
import native_audit as worker
from unicorn import UC_HOOK_CODE
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
PINS={
 'W145-LAB/audit.py':'32f4c7486e81ab2dd1bb6c3297c1f2822edc5e032c8e4d1a2bd70fe8b095c0d5',
 'W139-LAB/native_audit.py':'bfd8c2a8c75182d233c424ceb571ef96def06d32d97a2f7953b4200de869cc04',
 'W149-LAB/audit149.py':'c62068b0bd9d09d9ad85771c1e67d279eddbe300e9b3fa7c92759d928c66e14d',
 'W159-LAB/audit159.py':'3ae84a8110a7df074ac1224f3b6e932da6ac0449488b6ac98f1ba2735f8d8a9f',
 'STOCK-BUTTON-TIMING-DETAIL/verify_button_timing.py':'d9fb9c336522c7921a5132bd5fc871c87f1c114d398cda1980141f70c31ad3c6',
 'W158-LAB/audit158.py':'704e5f71aef7a468eb87b1b8ace896f7585b71f05468d369c00bf8d977180907'}
SCAN=0xe06c2c8;MAP=0x230027f0;PROFILE=M.SETTINGS
HIST=0x2300e70e;CURRENT=0x2300e70f;LAST=0x2300e710;GATE=0x2300e0d3;AGE=0x2300e00c
PENDING=0x2300e711;FLAGS=0x2300d3ac;QUEUE=0x2300ba74
# Previous W145 verified the synthetic logical phase fixture and ordinary
# direction mapping. Keep those known normal inputs; never access pin config.
def sha(b):return hashlib.sha256(b).hexdigest()
def raw(image,a,n):return image.get(S.flash_source(a)if a>=0x23000000 else a,n)
def ins(image,a):
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);i=next(d.disasm(raw(image,a,4),a,1));return i.mnemonic,i.op_str
def static(im,stock):
 rows=[]
 for name,a,n,k,meaning in (
  ('ordinary_wheel_scan_complete',SCAN,0x1a0,'N+','mode0 and three existing gated branch cases, complete normal scan code span'),
  ('ordinary_wheel_state_literals',0xe06c468,0x2c,'S','same existing ordinary state references; not a callable entry'),
  ('ordinary_phase_history_classifier_anchor',0xe06c2fa,0x28,'N+','changed phase 2-bit history, 6-bit triple and direction mapping'),
  ('ordinary_optional_wheel_gate_anchor',0xe06c366,0x58,'N+','existing logical age threshold and endpoint gate'),
  ('ordinary_wheel_worker_signed_delta_anchor',0xe06b21a,0x4a,'N+','ordinary mapped +/-1 and byte writeback; no saturation'),
  ('ordinary_wheel_map_queue_prefix',MAP,0x78,'N','existing normal action map/queue ownership'),
  ('ordinary_timer_wheel_dispatch_anchor',0xe06dd1a,0x14,'S','prior W159 actual ordinary scan cadence, not a new timing measurement')):
  b=raw(stock,a,n);assert b==raw(im,a,n),name
  rows.append(dict(name=name,address=hex(a),comparison_span_not_function_length=n,grade=k,meaning=meaning,sha256=sha(b)))
 assert ins(stock,0xe06c2dc)==('ldrb','r0, [r1, #0x14]')
 assert ins(stock,0xe06c37e)==('ldrh.w','lr, [r1, #0x15]')
 assert stock.u32(0xe06c46c)==LAST and stock.u32(0xe06c474)==CURRENT and stock.u32(0xe06c478)==HIST
 assert stock.u32(0xe06c48c)==GATE and stock.u32(0xe06c490)==AGE
 assert stock.u32(0xe06c488)==MAP|1
 assert ins(stock,0xe06b22e)==('adds','r3, #1')and ins(stock,0xe06b230)==('strb','r3, [r2]')
 assert ins(stock,0xe06b24e)==('subs','r3, #1')and ins(stock,0xe06b250)==('strb','r3, [r2]')
 assert ins(stock,0xe06dd28)==('bl',f'#{SCAN:#x}')
 return dict(entries=rows,history_keys_A=[7,56],history_keys_B=[11,52],
  mode_fields_profile_offsets=[0x14,0x15],ordinary_gate_age_source_not_proven=True,
  no_supported_user_configuration_writer_proven=True,worker_accumulator_width_bits=8)
class Ref:
 def __init__(self,mode,start=0,threshold=4):
  self.mode=mode;self.threshold=threshold;self.last=start;self.current=start;self.hist=start;self.gate=0;self.age=0
 def step(self,p,age=None):
  if age is not None:self.age=age
  self.current=p
  if self.mode and self.gate and self.age>=self.threshold:self.gate=0;self.age=0
  if p==self.last:return []
  self.last=p;self.hist=((self.hist<<2)|p)&255
  d={7:1,56:1,11:-1,52:-1}.get(self.hist&63,0)
  if self.mode==0:return [d]if d else []
  if p not in (0,3):return []
  if d:
   gated=self.mode==1 or self.mode==2 and d==1 or self.mode==3 and d==-1
   if gated and not self.gate:self.gate=1;self.age=0;return []
   if gated:self.age=0
   self.hist=p;return [d]
  self.hist=p;return []
 def state(self):return [self.last,self.current,self.hist,self.gate,self.age]
class Scan:
 def __init__(self,m,map_stub=True):
  self.m=m;self.phase=0;self.events=[];self.observations=0
  m.uc.mem_write(0x23007714+0x4c,b'\0');m.uc.mem_write(0x23007714+0x45,b'\1');m.uc.mem_write(0x2300e701,b'\0')
  for b,k in ((0,0x10),(1,0x11)):
   m.uc.mem_write(0x2300e135+16*b+2,b'\1');m.uc.mem_write(0x2300e135+16*b+4,bytes([k,0,0,0,0]))
  m.add_hook(UC_HOOK_CODE,self.observe,begin=0xe06c2de,end=0xe06c2de)
  if map_stub:m.stub(MAP,effect=self.capture)
 def observe(self,u,p,n,_):
  # Exactly the pre-established W145 virtual logical observation, not
  # mapped peripheral memory: supply the two existing samples, continue
  # native ordinary bit extraction and all subsequent state operations.
  v=((self.phase&2)<<4)|((self.phase&1)<<1)
  self.m.setreg('r3',v);self.m.setreg('r2',v);self.m.setreg('pc',0xe06c2e2|1);self.observations+=1
 def capture(self,c):
  k=c.byte(c.reg('r3'));assert k in (0x10,0x11) and c.reg('r0')==1 and c.reg('r1')==1
  self.events.append(1 if k==0x10 else -1);return 0
 def profile(self,index,mode,threshold):
  p=PROFILE+M.PROFILE_STRIDE*index
  self.m.uc.mem_write(p+0x14,bytes([mode]));self.m.uc.mem_write(p+0x15,struct.pack('<H',threshold))
 def reset(self,start,no_select=False):
  if not no_select:self.m.uc.mem_write(PROFILE+4,b'\0')
  self.m.uc.mem_write(HIST,bytes([start,start,start]));self.m.uc.mem_write(GATE,b'\0');self.m.uc.mem_write(AGE,b'\0\0')
 def state(self):
  m=self.m;return [m.byte(LAST),m.byte(CURRENT),m.byte(HIST),m.byte(GATE),int.from_bytes(m.uc.mem_read(AGE,2),'little')]
 def step(self,phase,age=None):
  self.phase=phase;self.events.clear()
  if age is not None:self.m.uc.mem_write(AGE,struct.pack('<H',age))
  self.m.run(SCAN);return list(self.events),self.state()
 def as_reference(self,ref,phase,age=None):
  got=self.step(phase,age);exp=(ref.step(phase,age),ref.state());assert got==exp,(ref.mode,phase,age,got,exp)
  return dict(logical_phase=phase,externally_supplied_age=age,mapped=got[0],ordinary_state=got[1])
NATURAL=[
 ('stable0',[0]*6,[]),('stable3',[3]*6,[]),
 ('complete_A',[0,1,3,2,0],[1,1]),('complete_B',[0,2,3,1,0],[-1,-1]),
 ('complete_A_start3',[3,2,0,1,3],[1,1]),('complete_B_start3',[3,1,0,2,3],[-1,-1]),
 ('A_with_repeats_and_return',[0,1,0,1,1,3,2,2,0],[1,1]),
 ('B_with_repeats_and_return',[0,2,0,2,2,3,1,1,0],[-1,-1]),
 ('incomplete_return',[0,1,0],[]),('half_cycle_reversal',[0,1,3,1,0],[1,-1]),
 ('two_bit_skip',[0,3,0],[]),('skip_then_valid_triple',[0,3,2,0],[1]),
 ('partial_then_static',[0,1,1,1,1],[]),
 ('complete_then_reverse',[0,1,3,2,0,2,3,1,0],[1,1,-1,-1])]
def natural(s):
 rows=[]
 for name,seq,expected in NATURAL:
  s.profile(0,0,4);s.reset(seq[0]);r=Ref(0,seq[0]);obs=[s.as_reference(r,p)for p in seq]
  e=[v for x in obs for v in x['mapped']];assert e==expected,(name,e,expected)
  rows.append(dict(case=name,synthetic_origin=seq[0],observations=obs,mapped=e,sum=sum(e)))
 return rows
def gates(s):
 rows=[]
 for mode,d in itertools.product((1,2,3),(1,-1)):
  s.profile(0,mode,4);s.reset(0);r=Ref(mode,0)
  seq=[0,1,3,2,0,1,3,2,0]if d==1 else [0,2,3,1,0,2,3,1,0]
  obs=[s.as_reference(r,p)for p in seq]
  gated=mode==1 or(mode==2 and d==1)or(mode==3 and d==-1)
  events=[v for o in obs for v in o['mapped']];assert events==[d]*(3 if gated else 4)
  rows.append(dict(synthetic_mode=mode,nominal_direction=d,gated_direction=gated,observations=obs,event_count=len(events)))
 # 1 below threshold vs at threshold during static observations; we do not
 # infer how the independently supplied existing age scalar advances.
 for age in (3,4,5):
  s.profile(0,1,4);s.reset(0);r=Ref(1,0)
  obs=[s.as_reference(r,p)for p in (0,1,3)]
  assert obs[-1]['mapped']==[] and obs[-1]['ordinary_state'][3]==1
  x=s.as_reference(r,3,age);obs.append(x)
  assert x['mapped']==[] and x['ordinary_state'][3]==int(age<4)
  obs.extend(s.as_reference(r,p)for p in (2,0))
  assert obs[-1]['mapped']==([1]if age<4 else [])
  rows.append(dict(synthetic_mode=1,threshold=4,static_age=age,observations=obs))
 # Direction bypass preserves existing non-expired age whereas gated mapping
 # resets it. Natural reversal after initial gate arm in mode2 or 3.
 for mode,d in ((2,1),(3,-1)):
  s.profile(0,mode,4);s.reset(0);r=Ref(mode,0)
  p=1 if d==1 else 2
  obs=[s.as_reference(r,x)for x in (0,p,3)]
  obs.append(s.as_reference(r,p,2));obs.append(s.as_reference(r,0))
  assert obs[-1]['mapped']==[-d] and obs[-1]['ordinary_state'][4]==2
  rows.append(dict(synthetic_mode=mode,opposite_direction_bypass_retains_age=True,observations=obs))
 return rows
def profile_phase(image):
 with Arm(image,layout=S.LAYOUT)as m:
  f=DPI(image,m);m.put32(CONF+4,0)
  s=Scan(m);s.profile(0,0,4);s.profile(1,1,4);s.reset(0);r=Ref(0,0)
  a=s.as_reference(r,1);before=s.state()
  f.select(2);assert m.byte(PROFILE+4)==1 and s.state()==before
  r.mode=1;x=s.as_reference(r,3);assert x['mapped']==[] and x['ordinary_state'][3]==1
  before=s.state();f.select(1);assert m.byte(PROFILE+4)==0 and s.state()==before
  r.mode=0;y=s.as_reference(r,3,4);assert y['ordinary_state'][3:]==[1,4]
  before=s.state();f.select(2);assert s.state()==before
  r.mode=1;z=s.as_reference(r,3);assert z['ordinary_state'][3:]==[0,0]
  return dict(native_legal_profile_index_selection=True,synthetic_internal_mode_values=True,
   old_partial_phase_history_preserved=True,mode0_retains_old_gate_until_mode1_check=True,observations=[a,x,y,z],
   full_physical_profile_apply_or_resume_not_executed=True)
def actual_worker(image):
 rows=[];worker.im=image
 for radio in (False,True):
  with Arm(image,layout=S.LAYOUT)as m:
   f=worker.Fixture(m,radio);m.stubs.pop(SCAN,None)
   s=Scan(m,map_stub=False)
   s.profile(0,0,4)
   # Real normal scan -> existing mapping -> ordinary RTOS message -> worker.
   # No XY acquisition and no USB/radio dispatch performed.
   for name,seq,ev in (NATURAL[2],NATURAL[3],NATURAL[6],NATURAL[9],NATURAL[12]):
    s.reset(seq[0]);m.uc.mem_write(PENDING,b'\0');m.put32(FLAGS,0);r=Ref(0,seq[0]);records=[];total=0
    for p in seq:
     s.step(p);d=r.step(p);assert s.state()==r.state()
     n=m.u32(QUEUE+32);assert n==len(d),(name,n,d)
     if n:f.wheel_run()
     total+=sum(d);assert f.info()[1]==total
     records.append((p,n,total))
    assert total==sum(ev)
    rows.append(dict(transport_fixture='wireless'if radio else 'wired',case=name,total_ordinary_pending=total,
     scan_to_native_queue_worker_observations=records,actual_transport_not_executed=True))
   # Confirm exact 8-bit numerical behavior in actual normal mapped worker,
   # with explicit synthetic seeded accumulator states (not physical backlog).
   for start,d in ((0,1),(0,-1),(126,1),(127,1),(-127,-1),(-128,-1),(127,-1),(-128,1)):
    m.uc.mem_write(PENDING,bytes([start&255]));m.put32(FLAGS,0)
    f.wheel_dispatch(d);f.wheel_run();got=f.info()[1]
    exp=((start+d+128)%256)-128;assert got==exp and f.info()[2]&2
    rows.append(dict(transport_fixture='wireless'if radio else 'wired',synthetic_seed_pending=start,
     ordinary_delta=d,observed_pending_signed=got,representation_wrap=not(-128<=start+d<=127),physical_reachability_not_proven=True))
 return rows
def stationary_xy_reports(image):
 # Compose the normal scan and existing mapped wheel worker with the prior
 # valid mode4 motion worker / normal software report acceptance fixture.
 # A valid synthetic raw displacement of zero is NOT "no sensor callback".
 from types import SimpleNamespace
 from audit158 import Native,prepare_mode4,current,MOTION_TCB,BUTTON_TCB,q,nodes,payload,body,depth
 rows=[]
 for radio,(name,seq,ev)in itertools.product((False,True),(NATURAL[2],NATURAL[3],NATURAL[0])):
  with Arm(image,layout=S.LAYOUT)as m:
   a=Native(m,image);prepare_mode4(m,image);m.stubs.pop(SCAN,None)
   seen=[]
   if radio:
    m.stub(0xe06ffc8,value=1);q.configure(m,1,0,8)
    m.stub(0xe088808,effect=lambda c:seen.append((c.reg('r0'),bytes(c.uc.mem_read(c.reg('r1'),8)).hex()))or 1)
   s=Scan(m,map_stub=False);s.profile(0,0,4);s.reset(seq[0])
   for p in seq:
    current(m,BUTTON_TCB,2);s.step(p)
    if m.u32(QUEUE+32):worker.Fixture.wheel_run(SimpleNamespace(m=m))
   expected=sum(ev);assert m.byte(PENDING)==expected&255
   def zero_motion():
    current(m,MOTION_TCB,6);q.produce(m,b'\xa0\xb7'+bytes(4));m.run(q.THREAD)
   zero_motion();assert m.byte(PENDING)==0
   if radio:
    assert len(seen)==int(bool(expected))
    if expected:assert seen[0][0]==8 and int.from_bytes(bytes.fromhex(seen[0][1])[3:4],'little',signed=True)==expected
    assert not nodes(m)
    outcome=list(seen)
   else:
    assert len(nodes(m))==int(bool(expected))
    outcome=[]
    if expected:
     b=payload(m,nodes(m)[0]);assert b==body(expected,0,0)
     outcome.append(b.hex())
    a.drain_source()
    if expected:assert depth(m)==1;a.finish()
    a.close()
   zero_motion()
   assert not nodes(m) and depth(m)==0 and len(seen)==(int(bool(expected))if radio else 0)
   rows.append(dict(transport_fixture='wireless'if radio else 'wired',case=name,normal_wheel_pending=expected,
    zero_xy_native_ordinary_report_boundary=outcome,extra_zero_xy_did_not_repeat=True,
    physical_transport_and_sensor_observation_fixtures=True))
 return rows
def native(image):
 with Arm(image,layout=S.LAYOUT)as m:
  s=Scan(m);m.uc.mem_write(PROFILE+4,b'\0')
  a=natural(s);b=gates(s)
 return dict(normal_logical_phase_sequences=a,existing_gate_branch_sequences=b,
  profile_index_boundary=profile_phase(image),ordinary_native_worker_replay=actual_worker(image),zero_xy_report_cases=stationary_xy_reports(image))
def main():
 for p,h in PINS.items():assert sha((R/p).read_bytes())==h,p
 im,stock=pinned();stat=static(im,stock);a=native(stock);b=native(im);assert a==b
 print(json.dumps(dict(scope='ordinary CPU fixture; no device/peripheral read or write; no firmware generated',
  stock_W134_identical=True,source_pins=PINS,static=stat,native_per_image=a,
  physical_encoder_detents_and_actual_gate_time_unknown=True),indent=2,sort_keys=True))
if __name__=='__main__':main()


