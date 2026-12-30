"""Known user profile save-request software contract; no persistence backend.
Native ordinary dirty-mark + deferred schedule request only. Normal settings
RAM observed by fixture at request boundary, NOT original serialization.
No device, media/flash, protected/unknown service, or firmware output.
"""
from pathlib import Path
import sys,json,hashlib,struct
HERE=Path(__file__).resolve().parent;R=HERE.parent;ROOT=R.parent
sys.path.insert(0,str(R/'W145-LAB'))
from audit import Arm,S,pinned
from ORCUS import mouse as M
sys.path.insert(0,str(R/'STOCK-MOUSE-FUNCTION-DETAIL'))
from verify_detail import DPI
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
PINS={
 'research/STOCK-USER-STATUS-DETAIL/REPORT.md':'62c0b79f52fd1a0aa709306f81010f3794be688d400e6fa031f434d7f626c0e0',
 'research/STOCK-USER-STATUS-DETAIL/evidence.json':'06a5e254148763f98d16b62306430b506d9b5483672b7f8656befdf3474d4fc5',
 'research/STOCK-MOUSE-FUNCTION-DETAIL/verify_detail.py':'2fe6625fd0eda39dd26e4bbabf54500ad022a4270d643475b6903e41e6c3a314',
 'research/W146-LAB/check146.py':'0e123bb2b67525dc47d0a3ef1a1e11012a434e4a20c331fa73ff73de4d1be691',
 'research/W146-LAB/evidence.json':'3b34a3bf6874f7805909b6dde960932e47165a7fcd81025bd24c2042c34a3078',
 'research/STOCK-IDLE-LIFECYCLE-DETAIL/evidence.json':'f23b017c8d20999db9c69198dd5d8859522d5fd9bf0f85a84f33351f7ac36546',
 'research/W140-LAB/FactoryProtocol.cs':'d712f909577bca11f920089c4845d1931a9cfe0cebe46f438d9d0713b0b85298',
 'research/W140-LAB/FactoryForm.cs':'2e4b2e15c9c08b5b4e1c71105e518c0306bd08b2bba5bd10a07220e2700bdc0c',
}
# Ordinary global dirty mark and work request taken directly from the known
# ordinary save helper. No access to actual target addresses/device.
DIRTY=0x2300d3a0;WORK=0x2300ad28;QUEUE=0x2300ae08;SCHED=0xe07db68
FOLLOW=0xe073588;REFRESH=0xe06d678
TABLE=((1600,1600),(3200,3200));TABLE2=((1600,1600),(4000,4000))
SPANS=(('known_save_common_software_selector_prefix',0xe0737f4,0xe073808),('known_type8_global_dirty_and_tail',0xe07381c,0xe07383a),('known_type8_work_request_wrapper',0xe073588,0xe073598),('known_inactive_DPI_table_no_save_branch',0xe070df4,0xe070dfa),('known_active_DPI_table_save_call',0xe070e52,0xe070e5a),('known_stage_save_call',0xe070fc4,0xe070fcc),('known_profile_change_save_call',0xe0721b6,0xe0721c4))
def sha(b):return hashlib.sha256(b).hexdigest()
def static(im,st):
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);out=[]
 for n,a,b in SPANS:
  raw=st.get(a,b-a);assert raw==im.get(a,b-a)and len(raw)==b-a
  out.append(dict(name=n,start=hex(a),end_exclusive=hex(b),comparison_span_not_full_function_size=b-a,sha256=sha(raw),stock_W134_equal=True))
 assert st.u32(0xe073868)==DIRTY and st.u32(0xe073598)==QUEUE and QUEUE-0xe0==WORK
 def inst(a):
  i=next(d.disasm(st.get(a,4),a,1));return i.mnemonic,i.op_str
 for a,op,operand in ((0xe0737f8,'bl','#0xe06ffc8'),(0xe073800,'bl','#0xe06d678'),(0xe07381c,'cmp','r4, #8'),(0xe073826,'orr','r1, r1, #4'),(0xe073836,'b.w','#0xe073588'),(0xe07358a,'movw','r2, #0x493e'),(0xe073594,'b.w','#0xe07db68')):assert inst(a)==(op,operand),(hex(a),inst(a))
 # Prior W146 bounded ordinary shutdown prefix only. Filter ONLY known save
 # targets: do not chase/hypothesize any unverified callees, and do not run.
 a=0xe06d538;b=0xe06d5e4;raw=st.get(a,b-a);assert raw==im.get(a,b-a)
 targets={f'#{a:#x}'for a in(M.SCHEDULE_SAVE,FOLLOW,SCHED)}
 hits=[hex(i.address) for i in d.disasm(raw,a)if i.mnemonic in('bl','b.w')and i.op_str in targets];assert hits==[]
 return dict(spans=out,ordinary_type8_global_dirty_OR=4,ordinary_deferred_request_ticks=18750,persist_payload_not_associated_with_profile_in_request_arguments=True,
  previously_scoped_shutdown_prefix=dict(native_not_executed=True,comparison_span=[hex(a),hex(b)],sha256=sha(raw),known_direct_save_or_schedule_call_targets_found=hits,other_calls_and_later_shutdown_unexamined=True),
  physical_persistence_backend_not_examined=True)

class Fixture:
 def __init__(self,img,m):
  self.m=m;self.f=DPI(img,m);self.events=[];self.requests=[]
  assert m.u32(DIRTY)==0;m.stubs.pop(M.SCHEDULE_SAVE,None)
  # Ordinary pre-existing refresh request only, never enter its unknown
  # hardware-state guard. No actual scheduling worker or persistence backend.
  m.stub(REFRESH,effect=lambda c:self.events.append('idle_refresh_request')or 0)
  m.stub(0xe070b80,effect=lambda c:self.events.append('profile_apply_defer')or 0)
  def req(c):
   assert (c.reg('r0'),c.reg('r1'),c.reg('r2'),c.reg('r3'))==(WORK,QUEUE,18750,0)
   assert c.u32(DIRTY)==4
   self.events.append('same_global_save_work_request')
   # External test observer of already-known ordinary profile fields at the
   # scheduling boundary; not data copied by the original worker/scheduler.
   self.requests.append(dict(work_identity='same_known_ordinary_global_work',timeout_ticks=18750,dirty_mask=4,selected_profile=c.byte(M.SETTINGS+4)+1,
    observed_profile2_stage_table=self.table_ram(2),observation_is_fixture_not_serialization=True))
   return 0
  m.stub(SCHED,effect=req)
 def table_ram(self,p):
  a=M.SETTINGS+(p-1)*M.PROFILE_STRIDE;n=self.m.byte(a+0x3f);assert 1<=n<=5
  return [list(struct.unpack('<HH',self.m.uc.mem_read(a+0x41+4*i,4)))for i in range(n)]
 def read(self,p,expected):
  before=list(self.events);rq=len(self.requests);want=bytes([p,len(expected)])+b''.join(v.to_bytes(2,'big')for pair in expected for v in pair)
  assert self.f.call(1,0x81,[p,6],10)==want;assert self.table_ram(p)==[list(x)for x in expected]
  assert self.events==before and len(self.requests)==rq
 def put(self,p,data):self.f.stage_table(p,tuple(v for pair in data for v in pair))
 def clear(self):self.events.clear();self.requests.clear()
 def inactive_table(self):
  self.clear();self.put(2,TABLE);self.read(2,TABLE)
  assert self.m.byte(M.SETTINGS+4)==0 and self.m.u32(DIRTY)==0 and self.events==[]and self.requests==[]and self.f.sensor==[]
  return dict(profile2_table_readback=[list(x)for x in TABLE],active_profile=1,global_dirty_mask=0,software_events=[],work_request_count=0)
 def followup(self,kind):
  initial=self.inactive_table();self.clear();expected=['idle_refresh_request','same_global_save_work_request'];has_request=True
  if kind=='select_new_profile':self.f.select(2);expected+=['profile_apply_defer'];assert self.m.byte(M.SETTINGS+4)==1
  elif kind=='select_same_profile':self.f.select(1);expected=[];has_request=False
  elif kind=='active_profile_LOD':assert self.f.call(1,8,[1,0x17])==b'\x01\x17'
  elif kind=='inactive_profile_stage':self.f.stage(2,2)
  elif kind=='active_motion_sync_selector0':
   self.m.stub(0xe06ffc8,0);assert self.f.call(1,9,[1,1])==b'\x01\x01';expected=['same_global_save_work_request']
  else:raise AssertionError(kind)
  assert self.events==expected and len(self.requests)==int(has_request)and self.m.u32(DIRTY)==(4 if has_request else 0),(kind,self.events)
  self.read(2,TABLE)
  if has_request:assert self.requests[0]['observed_profile2_stage_table']==[list(x)for x in TABLE]
  return dict(case=kind,initial_inactive_table=initial,followup_software_events=list(self.events),dirty_after_followup=self.m.u32(DIRTY),work_requests=list(self.requests),profile2_table_still_in_ordinary_RAM=True,actual_save_inclusion_unknown=True)
 def existing_pending(self):
  # Only application-layer repeated request. Scheduler is a fixture and no
  # serialization/clear/drain simulated, so cannot claim real coalescing.
  self.clear();assert self.f.call(1,8,[1,0x87])==b'\x01\x87';assert self.m.u32(DIRTY)==4 and len(self.requests)==1
  before=len(self.requests);self.put(2,TABLE2);self.read(2,TABLE2);assert self.m.u32(DIRTY)==4 and len(self.requests)==before
  self.f.stage(2,2);assert len(self.requests)==2 and self.m.u32(DIRTY)==4
  assert self.requests[1]['observed_profile2_stage_table']==[list(x)for x in TABLE2]
  return dict(case='earlier_normal_save_request_then_inactive_table_then_stage',dirty_after_existing_request=4,no_new_request_on_inactive_table=True,second_normal_work_request_same_existing_identity=True,
   second_request_fixture_observations=self.requests[1],scheduler_reschedule_or_coalesce_unknown=True,actual_save_inclusion_unknown=True)

def replay(img):
 rows=[]
 for name in ('select_new_profile','select_same_profile','active_profile_LOD','inactive_profile_stage','active_motion_sync_selector0'):
  with Arm(img,layout=S.LAYOUT)as m:rows.append(Fixture(img,m).followup(name))
 with Arm(img,layout=S.LAYOUT)as m:
  f=Fixture(img,m);f.clear();f.put(1,TABLE);f.read(1,TABLE)
  assert f.events==['idle_refresh_request','same_global_save_work_request']and m.u32(DIRTY)==4 and len(f.requests)==1
  active=dict(case='ordinary_active_DPI_table_control',active_table_readback=True,software_events=list(f.events),global_dirty_mask=4,work_requests=len(f.requests),actual_persistence_unknown=True)
 with Arm(img,layout=S.LAYOUT)as m:pending=Fixture(img,m).existing_pending()
 return dict(sequences=rows,active_control=active,pending_control=pending)

def main():
 for p,want in PINS.items():assert sha((ROOT/p).read_bytes())==want,p
 form=(ROOT/'research/W140-LAB/FactoryForm.cs').read_text('utf-8-sig');protocol=(ROOT/'research/W140-LAB/FactoryProtocol.cs').read_text('utf-8-sig')
 assert '\u6301\u4e45\u5316\u7531\u539f\u5382\u8d1f\u8d23'in form and '\u4e0d\u80fd\u4fdd\u8bc1\u65ad\u7535\u7ed3\u679c'in form and '\u8bf7\u6c42\u503c\u5df2\u8bfb\u56de\u6838\u5bf9'in form
 assert 'var p=(byte)before.Profile' in protocol and 'var before=Read(previous.Schema)'in protocol
 im,st=pinned();facts=static(im,st);a=replay(st);b=replay(im);assert a==b
 print(json.dumps(dict(no_device=True,no_MMIO=True,no_firmware_output=True,no_persistence_backend_execution_or_analysis=True,source_pin_count=len(PINS),static=facts,stock_W134_native_equal=True,independent_followup_sequences_per_image=5,active_DPI_table_control_per_image=1,existing_pending_request_control_per_image=1,evidence=a,
 limitations=['Global type8 dirty bit and 18750 tick request confirmed; derived 600 ms at 31250 tick/s is nominal request only, not actual commit delay or completion.', 'An inactive table remains in known ordinary RAM at later global save request; observer snapshot is not firmware serialization. Actual dirty granularity/worker snapshot and media persistence unverified.', 'Prior bounded shutdown prefix has no direct known save call; other callbacks, later shutdown, drain and reboot values unknown; no shutdown execution or unknown hardware/flash analysis.', 'W140 edits selected profile and explicitly labels readback versus persistence; no current ordinary UI bug established.']),indent=2))
if __name__=='__main__':main()

