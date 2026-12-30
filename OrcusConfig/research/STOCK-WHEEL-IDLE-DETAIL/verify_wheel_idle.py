"""Ordinary wheel ownership when valid mode4 has no decoded motion callback.
All execution in virtual CPU. Original timer due/read+ack and scanner external
reads are replaced by already-known ordinary event/observation fixture
boundaries. No peripheral mapped or real device/firmware operations.
"""
from pathlib import Path
from types import SimpleNamespace
import sys,json,hashlib,itertools
HERE=Path(__file__).resolve().parent;R=HERE.parent
sys.path.insert(0,str(R/'STOCK-WHEEL-FUNCTION-DETAIL'));sys.path.insert(0,str(R/'W152-LAB'))
from verify_wheel_detail import Arm,S,pinned,Scan,worker,SCAN,PROFILE,PENDING,FLAGS,QUEUE,raw,ins,sha
from audit158 import Native,prepare_mode4,current,MOTION_TCB,BUTTON_TCB,q,nodes,payload,body,depth
from audit153 import DT
from audit152 import sof_event
from ORCUS import mouse as MM
from unicorn import UC_HOOK_CODE
PINS={
 'STOCK-WHEEL-FUNCTION-DETAIL/verify_wheel_detail.py':'14fdfd981c5d22752d3b65e9ff5a06d2cefc1d5dd8a9734d440120099ca2c6c7',
 'STOCK-WHEEL-FUNCTION-DETAIL/evidence.json':'6b02bf1bd0cb6d0686734705b61595b1d38fe94e69cd93bc8d2e79516d1c92e0',
 'W145-LAB/audit.py':'32f4c7486e81ab2dd1bb6c3297c1f2822edc5e032c8e4d1a2bd70fe8b095c0d5',
 'W152-LAB/audit152.py':'4bfdbbce8e54f16e1b42847361277a177984a0256c98cc4309d8cec7c9d9d13e',
 'W146-LAB/check146.py':'0e123bb2b67525dc47d0a3ef1a1e11012a434e4a20c331fa73ff73de4d1be691',
 'W154-LAB/audit154.py':'8a70f097025f960aeb8b6b81a68b5e8cbc9e40a56e32bd46e3ad9bde5ff8350c',
 'W159-LAB/audit159.py':'3ae84a8110a7df074ac1224f3b6e932da6ac0449488b6ac98f1ba2735f8d8a9f'}
IRQ=0xe06dce8;SELECT=0xe072a7c;LAUNCH=0xe07efbc;MAINT=0xe0692dc
MOTION_CB=0xe072d64;SOURCE=0xe06df88;RF=0xe088808;WORKER=0xe06b18c
REBIND=0xe072a20
from audit import CONF,DESC,REPORT_DIV,REPORT_COUNT
BUSY_MARK=0x2300df78
SOF_DISPATCH=0xe081a80;SOF_APP=0xe080596;BUTTON_RF=0x23003fd0
NAMES={IRQ:'ordinary_timer_irq_software',SELECT:'mode4_report_selector',LAUNCH:'mode4_normal_launch',
 MAINT:'inactive_optional_maintenance',SCAN:'ordinary_wheel_scan',MOTION_CB:'decoded_motion_callback',
 SOURCE:'ordinary_source_publish',SOF_DISPATCH:'software_sof_class_dispatch',SOF_APP:'ordinary_mouse_sof_callback',
 WORKER:'ordinary_button_wheel_worker',REBIND:'mode4_rebind_wrapper'}
def static(im,stock):
 entries=[]
 def add(name,a,n,k,meaning):
  b=raw(stock,a,n);assert b==raw(im,a,n),name
  entries.append(dict(name=name,address=hex(a),comparison_span_not_function_length=n,grade=k,meaning=meaning,sha256=sha(b)))
 for name,a,n,k,meaning in (
  ('ordinary_timer_software_order',0xe06dd02,0x52,'N+','normal select then periodic inactive maintenance and normal scan'),
  ('ordinary_mode4_report_selector',SELECT,0x34,'N+','when valid descriptor has launch callback, tail dispatch rather than fallback source'),
  ('ordinary_mode4_launch_prefix',LAUNCH,0x48,'N+','known ordinary readiness/busy decision; external SPI launch fixture'),
  ('ordinary_wheel_worker_signed_path',0xe06b21a,0x4a,'N+','update byte and normal flag, loop to queue receive, no wheel report'),
  ('ordinary_inactive_maintenance',MAINT,0x32,'N+','optional gate disabled: clear ordinary statistics, no source path'),
  ('ordinary_wired_motion_wheel_consume_anchor',0xe07300a,0x64,'N','motion callback reads ordinary flags/pending, ordinary source success permits clear'),
  ('ordinary_wireless_motion_wheel_consume_anchor',0xe072f52,0x42,'N','motion callback reads ordinary flags/pending, ordinary RF acceptance permits clear'),
  ('ordinary_mouse_class_sof_callback',SOF_APP,2,'N','existing registered no-op mouse class SOF callback'),
  ('ordinary_mode4_rebind_wrapper',REBIND,0x2c,'N+','ordinary descriptor selection/rebind prefix, external callback not executed'),
  ('ordinary_resume_rebind_call_anchor',0xe06d448,4,'S','actual ordinary runtime resume call, full surrounding services not executed'),
  ('ordinary_resume_initial_call_anchor',0xe06d3e0,4,'S','actual ordinary runtime initial call, full services not executed')):
   add(name,a,n,k,meaning)
 assert ins(stock,0xe06dd02)==('bl',f'#{SELECT:#x}')and ins(stock,0xe06dd28)==('bl',f'#{SCAN:#x}')and ins(stock,0xe06dd30)==('bl',f'#{MAINT:#x}')
 assert ins(stock,0xe072aae)==('bx','r3')  # actual descriptor launch
 assert raw(stock,SOF_APP,2)==bytes.fromhex('7047')
 assert ins(stock,0xe06d448)==('bl',f'#{REBIND:#x}')and ins(stock,0xe06d3e0)==('bl','#0xe0728c4')
 return dict(entries=entries,valid_mode4_launch_owner_precludes_missing_descriptor_fallback=True,
  ordinary_wheel_worker_no_direct_publish_in_scoped_increment_branch=True,registered_mouse_class_sof_noop=True,
  full_resume_and_active_optional_maintenance_not_claimed=True)
class Lab:
 def __init__(self,image,m,radio,initial_busy):
  self.image=image;self.m=m;self.radio=radio;self.a=Native(m,image);prepare_mode4(m,image)
  m.stubs.pop(SCAN,None);m.stubs.pop(MAINT,None)
  self.rf=[];self.buttons_rf=[];self.trace=[];self.low_launch=[]
  if radio:
   m.stub(0xe06ffc8,value=1);q.configure(m,1,0,8)
   m.stub(RF,effect=lambda c:self.rf.append((c.reg('r0'),bytes(c.uc.mem_read(c.reg('r1'),8)).hex()))or 1)
   # Known ordinary direct button boundary from W139. No RF internals.
   m.stub(BUTTON_RF,effect=lambda c:self.buttons_rf.append(c.reg('r0'))or 1)
   m.stub(0x23003f48,value=0)
  self.s=Scan(m,map_stub=False);self.s.profile(0,0,4);self.s.reset(0)
  m.uc.mem_write(PROFILE+0x19,b'\0')
  m.uc.mem_write(image.u32(0xe06dd6c),b'\0');m.uc.mem_write(image.u32(0xe06dd78),b'\0')
  assert m.byte(MM.TICKS)==8 and m.byte(REPORT_DIV)==1 and m.u32(CONF+4)==DESC
  pidx=m.byte(image.u32(0xe068a6c)+4)
  assert m.byte(image.u32(0xe0689c4)+28*pidx)==0 # known inactive optional branch
  # Prior W145 established ordinary normal launch state. No external hardware.
  m.uc.mem_write(0x2300f382,b'\1');m.uc.mem_write(0x2300f377,b'\xb7\0');m.uc.mem_write(0x2300f375,b'\0')
  m.put32(BUSY_MARK,int(initial_busy));m.put32(0x2300df80,0)
  m.stub(0xe087d88,value=0);m.stub(0xe06dc34,effect=self.launch)
  m.add_hook(UC_HOOK_CODE,self.due,begin=0xe06dcf2,end=0xe06dcf2)
  m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:self.trace.append(NAMES[p])if p in NAMES else None)
 def due(self,u,p,n,_):
  # Original software accepted-due branch after existing flag read/ack.
  # r5=0 is its already-known success-path value. No MMIO instruction.
  self.m.setreg('r5',0);self.m.setreg('pc',0xe06dd02|1)
 def launch(self,c):
  # One accepted ordinary lower launch; no decoded callback until explicit
  # positive control. Existing ordinary busy software bit is modeled.
  self.low_launch.append(True);c.put32(BUSY_MARK,1);return 1
 def signed_pending(self):
  v=self.m.byte(PENDING);return v-256 if v&128 else v
 def queue_worker(self):
  m=self.m;n=m.u32(QUEUE+32)
  if n:
   assert n==1;current(m,BUTTON_TCB,2);worker.Fixture.wheel_run(SimpleNamespace(m=m))
  assert m.u32(QUEUE+32)==0
  return n
 def empty_report(self):
  assert not nodes(self.m) and depth(self.m)==0 and not self.a.live and not self.rf
 def no_callback(self):
  assert self.trace.count('decoded_motion_callback')==0 and self.m.u32(q.Q+32)==0
 def snap(self):
  return dict(pending_wheel=self.signed_pending(),ordinary_wheel_flag=bool(self.m.u32(FLAGS)&2),
   ordinary_motion_queue_depth=self.m.u32(q.Q+32),decoded_motion_count=self.trace.count('decoded_motion_callback'))
 def tick(self,p):
  self.s.phase=p;before=self.trace.count('decoded_motion_callback');pub=self.trace.count('ordinary_source_publish');self.m.run(IRQ)
  n=self.queue_worker();assert self.trace.count('decoded_motion_callback')==before and self.trace.count('ordinary_source_publish')==pub
  self.no_callback();self.empty_report()
  return dict(logical_phase=p,normal_wheel_messages=n,**self.snap())
 def button_only(self):
  # Genuine existing normal press/release and their queue consumption, with
  # retained wheel. Do not construct new report body or alternate sender.
  before=self.snap();out=[]
  for down in (True,False):
   self.a.button(1,down);assert self.queue_worker()==1
   if self.radio:
    assert self.buttons_rf[-1]==7 and not self.rf
    out.append(dict(button_down=down,normal_button_kind=7))
   else:
    b=self.a.accepted()[1];assert b==body(0,0,0,button=int(down)).hex()
    self.a.finish();self.a.close();out.append(dict(button_down=down,wired_wheel_byte=0))
   assert self.snap()==before
  self.empty_report()
  return out
 def software_sof(self,n):
  assert not self.radio;before=self.snap();pub=self.trace.count('ordinary_source_publish')
  prior=self.trace.count('ordinary_mouse_sof_callback')
  for _ in range(n):
   current(self.m,DT,-8);sof_event(self.m);self.empty_report();assert self.snap()==before
  assert self.trace.count('ordinary_mouse_sof_callback')-prior==n and self.trace.count('ordinary_source_publish')==pub
  return n
 def partial_rebind(self):
  m=self.m;before=self.snap();pub=self.trace.count('ordinary_source_publish');assert m.u32(CONF+4)==DESC
  # Original ordinary wrapper with existing opaque sensor callback boundary
  # provided by prepare_mode4 (W145 fixture). Not whole physical resume.
  assert m.run(REBIND,4)==1 and m.u32(CONF+4)==DESC
  assert m.byte(REPORT_DIV)==m.byte(REPORT_COUNT)==0
  self.empty_report();assert self.snap()==before and self.trace.count('ordinary_source_publish')==pub
  # Previously proven normal ordinary divider fixture restored, not MMIO.
  m.uc.mem_write(REPORT_DIV,b'\1')
  return dict(native_rebind_wrapper_only=True,existing_opaque_mode_service_stub=True,
   pending_unchanged=True,physical_resume_not_executed=True)
 def recovered_zero(self,expected):
  # Explicit positive-control arrival of one valid decoded zero-XY ordinary
  # sample, after the independent no-callback interval; not physical recovery.
  m=self.m;self.no_callback();pub=self.trace.count('ordinary_source_publish');assert self.signed_pending()==expected
  m.put32(BUSY_MARK,0)
  def valid_zero():
   current(m,MOTION_TCB,6);q.produce(m,b'\xa0\xb7'+bytes(4));m.run(q.THREAD)
  valid_zero();assert self.trace.count('decoded_motion_callback')==1 and self.signed_pending()==0 and not m.u32(FLAGS)&2
  if self.radio:
   assert len(self.rf)==1 and self.rf[0][0]==8
   assert int.from_bytes(bytes.fromhex(self.rf[0][1])[3:4],'little',signed=True)==expected
   answer=list(self.rf);assert not nodes(m)
  else:
   ns=nodes(m);assert len(ns)==1 and payload(m,ns[0])==body(expected,0,0)
   answer=[payload(m,ns[0]).hex()];self.a.drain_source();self.a.finish();self.a.close()
  valid_zero()
  assert self.trace.count('decoded_motion_callback')==2 and self.signed_pending()==0 and not nodes(m) and depth(m)==0
  if self.radio:assert len(self.rf)==1
  assert self.trace.count('ordinary_source_publish')==pub+int(not self.radio)
  return dict(first_ordinary_zero_displacement_callback_report=answer,
   first_callback_releases_retained_wheel_once=True,second_zero_callback_no_duplicate=True,
   physical_completion_and_recovery_not_executed=True)
def case(image,radio,d,extra):
 with Arm(image,layout=S.LAYOUT)as m:
  # Extra case starts with an existing ordinary busy state rather than
  # launching once here. Both preserve valid mode4 descriptor throughout.
  lab=Lab(image,m,radio,extra)
  seq=([0,1,3,2,0]if d==1 else [0,2,3,1,0])+[0]*11
  rows=[];buttons=[];sofs=0;rebind=None;total=0
  for i,p in enumerate(seq,1):
   row=lab.tick(p);rows.append(row);total+=row['normal_wheel_messages']*d
   assert lab.signed_pending()==total
   if i==6 and not radio:sofs+=lab.software_sof(3)
   if extra and i==8:
    buttons=lab.button_only();rebind=lab.partial_rebind()
    if not radio:sofs+=lab.software_sof(1)
  assert total==d*2 and lab.signed_pending()==total and lab.trace.count('decoded_motion_callback')==0
  assert lab.trace.count('mode4_report_selector')==16 and lab.trace.count('mode4_normal_launch')==16
  assert lab.trace.count('inactive_optional_maintenance')==2 and lab.trace.count('ordinary_wheel_scan')==16
  assert len(lab.low_launch)==(0 if extra else 1)
  assert lab.trace.count('ordinary_mouse_sof_callback')==sofs
  idle_counts={k:lab.trace.count(k)for k in NAMES.values()}
  assert idle_counts['ordinary_source_publish']==int(extra and not radio)
  final_idle=lab.snap();lab.empty_report()
  recovered=lab.recovered_zero(total)
  return dict(transport_fixture='wireless'if radio else 'wired',normal_logical_direction=d,
   accepted_lower_launch_fixture='already_busy'if extra else 'one_accepted_then_busy',
   original_due_software_events=16,original_inactive_maintenance_events=2,lower_launch_boundary_count=len(lab.low_launch),
   idle_trace_counts=idle_counts,idle_observations=rows,button_completions=buttons,ordinary_software_sof_count=sofs,
   partial_mode4_rebind=rebind,last_idle_state=final_idle,recovery_control=recovered)
def native(image):
 return [case(image,radio,d,extra)for radio,d,extra in itertools.product((False,True),(1,-1),(False,True))]
def main():
 for p,h in PINS.items():assert sha((R/p).read_bytes())==h,p
 im,stock=pinned();s=static(im,stock);a=native(stock);b=native(im);assert a==b
 print(json.dumps(dict(scope='ordinary CPU fixture only; no device, hardware controller or MMIO accessed',stock_W134_identical=True,
  pins=PINS,static=s,native_per_image=a,real_sensor_freeze_or_callback_delivery_proven=False,
  actual_end_to_end_latency_or_full_resume_proven=False),indent=2,sort_keys=True))
if __name__=='__main__':main()

