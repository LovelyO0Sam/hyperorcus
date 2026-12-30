"""Ordinary button continuation compensation and shutdown cleanup only.
Known normal native work init, six registered callbacks, logical input fixtures.
No GPIO or device access, unknown resource, firmware generation, or flashing.
"""
from pathlib import Path
import sys,json,itertools,hashlib
HERE=Path(__file__).resolve().parent; R=HERE.parent
sys.path.insert(0,str(R/'STOCK-BUTTON-TIMING-DETAIL'))
from verify_button_timing import Arm,S,pinned,Fixture,raw,inst,sha,ticks,EDGE,CONT,WORK,STATE,PROFILE,PCACHE,DESCRIPTORS
from unicorn import UC_HOOK_CODE
PINS={'STOCK-BUTTON-TIMING-DETAIL/verify_button_timing.py':'d9fb9c336522c7921a5132bd5fc871c87f1c114d398cda1980141f70c31ad3c6',
 'STOCK-BUTTON-TIMING-DETAIL/evidence.json':'2e564a72e58df7820ca54d779c02a1c46229945c22721c24f9d3365c1d98e35c',
 'W146-LAB/check146.py':'0e123bb2b67525dc47d0a3ef1a1e11012a434e4a20c331fa73ff73de4d1be691',
 'W135-LAB/native_differential.py':'16aea710cf61a9f43581bb5c361a0f2fc38665c60f7748137721e0ac5a752ca5'}
WQ=0x23009fd0
INIT=0xe08599e;CLEAN=0xe06abe8;CLEAN_END=0xe06ac38;CANCEL=0xe0859ba;READ=0xe069b00
# Native initializer/function/work object associations. Only six ordinary
# callbacks are executed; 0/1 require original external rearm operations.
TABLE=[
 (0xe069ca4,0xe06a104,0x2300a0b0,0),
 (0xe069cb4,0xe06a224,0x2300a0e0,0),
 (0xe069cc4,0xe06a358,0x2300a110,0x23007713),
 (0xe069cd4,0xe06a3a8,0x2300a140,0x23007712),
 (0xe069ce4,0xe06a3f8,0x2300a1d0,0),
 (0xe069d78,0xe06a450,0x2300a200,0),
 (0xe069d88,0xe06a4a8,0x2300a230,0),
 (0xe069e88,0xe06a500,0x2300a260,0)]
def static(im,stock):
 entries=[]
 def add(name,a,n,grade,meaning):
  b=raw(stock,a,n);assert b==raw(im,a,n),name
  entries.append(dict(name=name,address=hex(a),comparison_span_not_function_length=n,grade=grade,meaning=meaning,stock_W134_equal=True,sha256=sha(b)))
 # Registration is actually in the original ordinary workqueue setup.
 for b,(init,callback,work,cached)in enumerate(TABLE):
  add(f'ordinary_button_work_init_{b}',init,16,'N','initialize existing ordinary work object with original callback')
  assert stock.u32(init+8)==callback|1 and stock.u32(init+12)==work
  assert inst(stock,init+4)==('b.w',f'#{INIT:#x}')
  assert stock.u32(0xe06aca8+4*b)==work
  if b>=2:
   add(f'ordinary_button_continuation_wrapper_{b}',callback,0x40 if cached else 0x4c,'N+',
    'cached logical observation and compensation' if cached else 'ordinary read boundary, compensation and second-read guard')
  else:
   add(f'ordinary_button_alternate_wrapper_{b}',callback,0x14,'B','other original rearm operations not executed')
 for a,b in [(0xe06ab44,TABLE[0][0]),(0xe06ab48,TABLE[1][0]),(0xe06ab4c,TABLE[2][0]),(0xe06ab50,TABLE[3][0]),
  (0xe06ab58,TABLE[4][0]),(0xe06ab5c,TABLE[5][0]),(0xe06ab60,TABLE[6][0]),(0xe06d5dc,CLEAN)]:
  assert inst(stock,a)==('bl',f'#{b:#x}')
 assert inst(stock,0xe06ab6a)==('b.w',f'#{TABLE[7][0]:#x}')
 add('ordinary_button_workqueue_setup',0xe06ab28,0x46,'S','normal workqueue setup calls all eight original work initializers')
 add('ordinary_work_init',INIT,0x18,'N+','clear original software work object, store callback and initial flags')
 add('ordinary_button_stop_cleanup_prefix',CLEAN,0x50,'N+','cancel eight ordinary work items then clear six normal records')
 add('ordinary_work_cancel',CANCEL,0x26,'N+','ordinary timeout cancellation then pending work cancellation; no synchronous join shown')
 add('ordinary_timeout_cancel_prefix',0xe085830,0x1e,'S','clear native timeout-pending marker and request unlink if set')
 add('ordinary_timeout_unlink_no_link_boundary',0xe085c28,0x16,'N+','ordinary timeout cancellation no-link branch exercised; linked timer not executed')
 add('ordinary_queued_work_cancel_prefix',0xe08585c,0x4e,'S','existing queued/running state consulted; cancellation status returned, no join proved')
 add('ordinary_shutdown_button_cleanup_call',0xe06d5dc,4,'S','normal shutdown directly calls ordinary button cleanup')
 add('ordinary_button_start_init_prefix',0xe06ad60,0x36,'S','eight startup latch/pending bytes initialized; not proof of resume invocation')
 for a in (0xe06abec,0xe06abf2,0xe06abf8,0xe06abfe,0xe06ac04,0xe06ac0a,0xe06ac10,0xe06ac16):
  assert inst(stock,a)==('bl',f'#{CANCEL:#x}')
 assert inst(stock,0xe0859cc)==('bl','#0xe085830')and inst(stock,0xe0859d2)==('bl','#0xe08585c')
 return dict(entries=entries,registration_and_cleanup_same_eight_objects=True,normal_callbacks_native=6,
  special_callbacks_static_only=2,normal_stop_callsite_verified=True,normal_work_cancel_no_synchronous_join_proved=True,
  startup_prefix_not_proven_resume_path=True)
class Lab(Fixture):
 def __init__(self,image,m):
  super().__init__(image,m);self.trace=[];self.scheduled=[];self.reads=[];self.input_levels=[];self.cancelled=[]
  m.stub(WORK,effect=self.capture_submit)
  m.stub(READ,effect=self.observe)
  m.add_hook(UC_HOOK_CODE,self.enter)
  # Original pure normal work init; no actual queue/thread/peripheral setup.
  self.registrations=[]
  for init,callback,work,cached in TABLE:
   m.run(init);assert m.u32(work+4)==callback|1 and m.u32(work+0xc)==0x100
   self.registrations.append((hex(work),hex(m.u32(work+4))))
 def capture_submit(self,c):
  # Known ordinary work object and existing callback, not arbitrary pointer.
  q,w,n,h=[c.reg('r'+str(i))for i in range(4)]
  assert q==WQ and w==TABLE[self.b][2] and h==0
  assert self.m.u32(w+4)==TABLE[self.b][1]|1
  self.sched.append((n,h));self.scheduled.append((hex(w),n));return 1
 def observe(self,c):
  assert self.input_levels,'unexpected extra ordinary source read'
  v=self.input_levels.pop(0);self.reads.append(v);return v
 def enter(self,u,p,n,_):
  if p in (EDGE,CONT):self.trace.append(('edge'if p==EDGE else 'continuation',self.m.reg('r1')))
  if p==CANCEL:self.cancelled.append(self.m.reg('r0'))
 def rec(self):
  r=self.m.uc.mem_read(self.state,12);return [r[0],r[1],r[10]]
 def clear(self):
  self.events.clear();self.sched.clear();self.reads.clear();self.trace.clear();self.scheduled.clear()
 def edge(self,level):
  self.clear();self.step(False,level);assert self.trace==[('edge',level)]
  return self.view()
 def view(self):
  return dict(native_calls=list(self.trace),ordinary_reads=list(self.reads),mapped=[e[0]for e in self.events],
   timeout_ticks=[t[1]for t in self.scheduled],ordinary_record=self.rec())
 def callback(self,levels):
  self.clear();_,cb,work,cached=TABLE[self.b]
  if cached:
   assert len(levels)==1;self.m.uc.mem_write(cached,bytes(levels))
  else:self.input_levels.extend(levels)
  # Invoke the actual registered work handler previously initialized by stock.
  # The work scheduler delivery opportunity and external logical observations
  # are fixtures; no GPIO/clock service is executed.
  self.m.run(self.m.u32(work+4)&~1,work)
  assert not self.input_levels,('unused fixture reads',levels,self.trace)
  return self.view()
 def levels(self,v,again=False,second=None):
  return (v,)if TABLE[self.b][3]or not again else (v,v if second is None else second)
 def setup(self,b,flags,ds):
  self.speed(1,flags);self.delays(1,ds);self.reset(b)
 def pending_pair(self,b,rapid):
  # Actual natural press; then no new delivered edge during post-accept
  # pending. The existing future callback sees the changed logical state.
  flags=(int(rapid and b==2),int(rapid and b==3))
  pre=(5,7) # all nonzero; controls prove normal deferred compensation
  ds=(*pre,2,3,9,11)
  self.setup(b,flags,ds)
  first=self.edge(0);rows=[first]
  if not rapid:
   assert first['mapped']==[] and first['timeout_ticks']==[157]
   rows.append(self.callback((0,)))
  assert rows[-1]['mapped']==[1] and rows[-1]['ordinary_record']==[0,1,1]
  # Release occurs during pending, but there is no EDGE delivery at all.
  released=self.callback((1,));rows.append(released)
  assert released['native_calls']==[('continuation',1),('continuation',1)]
  if not rapid:
   assert released['mapped']==[] and released['timeout_ticks']==[219]
   rows.append(self.callback((1,)))
  assert rows[-1]['mapped']==[0] and rows[-1]['ordinary_record']==[1,0,1]
  # Press again during post-release pending, no new EDGE delivery.
  pressed=self.callback(self.levels(0,True));rows.append(pressed)
  assert pressed['native_calls']==[('continuation',0),('edge',0)]
  if not rapid:
   assert pressed['mapped']==[] and pressed['timeout_ticks']==[157]
   rows.append(self.callback((0,)))
  assert rows[-1]['mapped']==[1] and rows[-1]['ordinary_record']==[0,1,1]
  stable=self.callback((0,));rows.append(stable)
  assert stable['mapped']==[] and stable['ordinary_record']==[0,1,0]
  assert [e for row in rows for e in row['mapped']]==[1,0,1]
  return dict(slot=b,rapid=rapid,observations=rows,no_new_external_edge_during_two_pending_windows=True)
 def reread_guard(self,b):
  assert b>=4
  self.setup(b,(0,0),(0,0,2,3,9,11))
  p=self.edge(0);assert p['mapped']==[1]
  r=self.callback((1,));assert r['mapped']==[0]
  # A brief observed press returns to released before the wrapper's second
  # ordinary read. Actual native code must NOT map it as a press.
  first=self.callback((0,1))
  assert first['native_calls']==[('continuation',0)] and first['ordinary_reads']==[0,1]
  assert first['mapped']==[] and first['ordinary_record']==[1,0,0]
  nxt=self.edge(0);assert nxt['mapped']==[1]
  return dict(slot=b,first_read_press_second_read_release=first,subsequent_normal_press=nxt)
 def indistinguishable_hold(self,b):
  # Complete intervening pulse that returns to previous level before timeout
  # produces the same observed input as no pulse. No intermediate histories
  # injected; this is a negative observation boundary, not a firmware defect.
  self.setup(b,(0,0),(0,0,2,3,9,11));assert self.edge(0)['mapped']==[1]
  x=self.callback((0,));assert x['mapped']==[] and x['ordinary_record']==[0,1,0]
  assert x['native_calls']==[('continuation',0)]
  return dict(slot=b,same_level_at_expiry=x,unobservable_intermediate_transitions_not_reconstructed=True)
 def profile_pending(self,apply):
  self.f.select(1);self.setup(2,(1,0),(5,7,2,3,9,11))
  self.speed(2,(0,0));self.delays(2,(11,13,4,6,15,17),False)
  p=self.edge(0);assert p['mapped']==[1] and p['ordinary_record']==[0,1,1]
  self.f.select(2);assert self.m.byte(PROFILE+4)==1 and self.rec()==[0,1,1]
  if apply:self.m.run(0xe06c108)
  # Ordinary release observed by existing continuation, with new profile
  # Rapid off. Pending old press is not cleared by legal index selection.
  r=self.callback((1,));assert r['mapped']==[] and r['native_calls']==[('continuation',1),('continuation',1)]
  assert r['timeout_ticks']==[ticks(13 if apply else 7)]
  r2=self.callback((1,));assert r2['mapped']==[0] and r2['timeout_ticks']==[ticks(6 if apply else 3)]
  self.f.select(1)
  return dict(cache_apply=apply,pending_preserved_after_profile_select=True,release_recovery=r,release_mapped=r2,
   intended_mapping_generation_and_real_interleavings_unknown=True)
 def cleanup(self):
  # Work delivery remains a stub in ordinary sequences. All eight initialized
  # actual work objects are idle on the native kernel side; the observed
  # logical pending/confirmation states come from actual normal edge code.
  self.f.select(1);self.speed(1,(1,1));self.delays(1,(5,7,2,3,9,11))
  for b in range(8):
   self.reset(b)
   if b>=2:self.edge(0)
  before=bytes(self.m.uc.mem_read(STATE,96));self.cancelled.clear()
  self.m.ends.add(CLEAN_END);self.m.run(CLEAN);self.m.ends.remove(CLEAN_END)
  assert self.m.reg('pc')==CLEAN_END and self.cancelled==[t[2]for t in TABLE]
  after=bytes(self.m.uc.mem_read(STATE,96))
  assert before[:24]==after[:24]
  def record(s,i):return [s[12*i+j]for j in (0,1,10,11)]
  assert all(record(after,i)==[1,0,0,0]for i in range(2,8))
  assert all(self.m.u32(t[2]+0xc)==0x100 for t in TABLE)
  # Fresh natural edge after cleanup shows cleared normal state; actual resume
  # path and first physical event delivery are intentionally not simulated.
  self.b=4;self.state=STATE+4*12
  x=self.edge(0);assert x['ordinary_record']==[0,0,0] and x['timeout_ticks']==[157]
  return dict(before=[record(before,i)for i in range(8)],after=[record(after,i)for i in range(8)],
   original_cancel_calls=[hex(x)for x in self.cancelled],idle_native_work_objects_cancelled=True,
   actual_linked_timers_or_running_work_not_executed=True,final_hardware_teardown_not_executed=True,
   fresh_virtual_edge_after_cleanup=x)
def marker_cancellation(image):
 # Native regular work-submit sets timeout-pending state for two actual
 # ordinary presses. The lower existing timeout-list insert is recorded,
 # never connected to a real tick/clock. Native cancellation of these
 # *unlinked* timeout markers can therefore take its ordinary no-link path.
 with Arm(image,layout=S.LAYOUT)as m:
  f=Lab(image,m);f.speed(1,(1,0));f.delays(1,(5,7,2,3,9,11))
  inserted=[];unlinks=[]
  m.stubs.pop(WORK,None)
  m.stub(0xe07e670,effect=lambda c:inserted.append((c.reg('r0'),c.reg('r2'),c.reg('r3')))or 0)
  m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:unlinks.append(m.reg('r0'))if p==0xe085c28 else None)
  before=[]
  for b in (2,4):
   f.reset(b);m.run(EDGE,b,0)
   work=TABLE[b][2];assert m.u32(work+0xc)==0x108
   assert m.u32(work+0x10)==0 # timer-list insertion boundary recorded, not executed
   before.append((b,m.u32(work+0xc),f.rec()))
  assert inserted==[(TABLE[2][2]+0x10,63,0),(TABLE[4][2]+0x10,157,0)]
  f.cancelled.clear()
  m.ends.add(CLEAN_END);m.run(CLEAN);m.ends.remove(CLEAN_END)
  assert m.reg('pc')==CLEAN_END and f.cancelled==[t[2]for t in TABLE]
  assert unlinks==[TABLE[b][2]+0x10 for b in (2,4)]
  after=[]
  for b in (2,4):
   s=STATE+b*12;work=TABLE[b][2];r=m.uc.mem_read(s,12)
   assert m.u32(work+0xc)==0x100 and [r[0],r[1],r[10]]==[1,0,0]
   after.append((b,m.u32(work+0xc),[r[0],r[1],r[10]]))
  return dict(native_positive_work_submit=True,recorded_timeout_insert_requests=inserted,
   native_timeout_pending_flags_before=before,native_cancel_unlink_requests=unlinks,
   flags_and_records_after=after,timeout_list_never_linked=True,physical_timer_and_running_cancel_not_proven=True)
def native(image):
 with Arm(image,layout=S.LAYOUT)as m:
  f=Lab(image,m)
  nominal=[f.pending_pair(b,False)for b in range(2,8)]+[f.pending_pair(b,True)for b in (2,3)]
  rereads=[f.reread_guard(b)for b in range(4,8)]
  boundaries=[f.indistinguishable_hold(b)for b in range(2,8)]
  profiles=[f.profile_pending(apply)for apply in (False,True)]
  clean=f.cleanup()
  return dict(work_initializers=f.registrations,normal_recovery_sequences=nominal,reread_guard=rereads,
   indistinguishable_observation=boundaries,profile_pending=profiles,cleanup=clean,timeout_marker_cancellation=marker_cancellation(image))
def main():
 for p,h in PINS.items():assert sha((R/p).read_bytes())==h,p
 im,stock=pinned();s=static(im,stock);a=native(stock);b=native(im);assert a==b
 print(json.dumps(dict(scope='known ordinary native CPU; no device, peripheral or firmware write',
  both_images_identical=True,pins=PINS,static=s,native_per_image=a,
  physical_callback_delivery_or_switch_timing_proven=False,full_resume_or_across_epoch_ownership_proven=False),indent=2,sort_keys=True))
if __name__=='__main__':main()

