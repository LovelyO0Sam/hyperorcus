"""Ordinary profile/DPI/rate auxiliary state and deferred rate request.
No LED or hardware semantics assigned; no device or firmware output.
Existing legal W140 settings only, ordinary CPU replay. Unknown work consumer
and lower scheduling list not executed; no unknown resources or MMIO.
"""
from pathlib import Path
import sys,json,hashlib
HERE=Path(__file__).resolve().parent;R=HERE.parent;ROOT=R.parent
sys.path.insert(0,str(R/'W145-LAB'))
from audit import Arm,S,pinned
from ORCUS import mouse as M
sys.path.insert(0,str(R/'STOCK-MOUSE-FUNCTION-DETAIL'))
from verify_detail import DPI
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
PINS={
 'research/W140-LAB/FactoryProtocol.cs':'d712f909577bca11f920089c4845d1931a9cfe0cebe46f438d9d0713b0b85298',
 'research/W140-LAB/FactoryForm.cs':'2e4b2e15c9c08b5b4e1c71105e518c0306bd08b2bba5bd10a07220e2700bdc0c',
 'research/STOCK-MOUSE-FUNCTION-DETAIL/verify_detail.py':'2fe6625fd0eda39dd26e4bbabf54500ad022a4270d643475b6903e41e6c3a314',
 'research/STOCK-LOD-SETTINGS-DETAIL/REPORT.md':'c8a93fa66324d8124628a9c027729468053cd0a6b78452f612dba4fc1f891952',
 'research/STOCK-LOD-SETTINGS-DETAIL/evidence.json':'2a5b80b7b28db1a20a87a2273b3d0f066f40e7c28e425d81d881182a25ad0ce6',
 'research/W159-LAB/audit159.py':'3ae84a8110a7df074ac1224f3b6e932da6ac0449488b6ac98f1ba2735f8d8a9f',
 'research/W159-LAB/evidence.json':'06d56be5017ec93b626754ddcf7f65ed5a1ac2c2b173d40ab63f1e45bc4a0de4',
 'research/STOCK-IDLE-LIFECYCLE-DETAIL/evidence.json':'f23b017c8d20999db9c69198dd5d8859522d5fd9bf0f85a84f33351f7ac36546',
}
# Ordinary application RAM only, used in virtual fixtures from legal getters.
PROFILE=0x2300bb04;RATE=0x2300bb28;DPI_MARKER=0x2300bb40;STAGE_FLAG=0x2300e1c4
RATE_ORDINALS=0x2300e6fe;KNOWN_WORK=0x2300a8a8;KNOWN_QUEUE=0x2300a958
RATES=((500,2,2),(1000,1,3),(2000,32,4),(4000,64,5),(8000,128,6))
SPANS=(
 ('profile_select_auxiliary_state_tail',0xe0721c4,0xe0721da),
 ('dpi_table_inactive_return_gate',0xe070df4,0xe070dfa),
 ('dpi_table_active_save_and_common_marker',0xe070e52,0xe070e6a),
 ('dpi_stage_save_and_flag',0xe070fc4,0xe070fd6),
 ('ordinary_rate_storage_cache_and_notify_tail',0xe070d24,0xe070d76),
 ('ordinary_rate_selector_alternate_path',0xe070d7a,0xe070dae),
 ('ordinary_rate_enum_lookup',0xe06ffa8,0xe06ffc2),
 ('ordinary_rate_delayed_work_wrapper',0xe06ff90,0xe06ffa4),
 ('ordinary_rate_positive_timeout_conversion',0xe06ff10,0xe06ff3a),
)
def sha(b):return hashlib.sha256(b).hexdigest()
def static(im,st):
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);out=[]
 for n,a,b in SPANS:
  raw=st.get(a,b-a);assert raw==im.get(a,b-a)and len(raw)==b-a
  out.append(dict(name=n,start=hex(a),end_exclusive=hex(b),comparison_span_not_full_function_size=b-a,sha256=sha(raw),stock_W134_equal=True))
 for addr,value in {0xe0722a8:PROFILE,0xe070f38:RATE,0xe070f44:DPI_MARKER,0xe071204:DPI_MARKER,0xe071200:STAGE_FLAG,0xe070f30:RATE_ORDINALS,0xe06ffa4:KNOWN_QUEUE,0xe06ff3c:KNOWN_QUEUE}.items():assert st.u32(addr)==value
 assert len({PROFILE,RATE,DPI_MARKER,STAGE_FLAG,0x2300bb1c,0x2300bb10})==6
 tbl=st.get(st.u32(0xe06ffc4),7);assert all(tbl[idx]==raw for _,raw,idx in RATES)
 def inst(a):
  i=next(d.disasm(st.get(a,4),a,1));return i.mnemonic,i.op_str
 for a,op,operand in ((0xe070df8,'bne','#0xe070d76'),(0xe070d3a,'bl','#0xe06ffa8'),(0xe070d54,'movs','r0, #5'),(0xe070d56,'bl','#0xe06ff90'),(0xe06ffa0,'b.w','#0xe06ff10'),(0xe06ff10,'movw','r3, #0x7a12'),(0xe06ff16,'mov.w','r2, #0x3e8'),(0xe06ff20,'addw','r0, r0, #0x3e7'),(0xe06ff36,'b.w','#0xe07db68')):assert inst(a)==(op,operand),(hex(a),inst(a))
 return dict(spans=out,marker_provenance_distinct=True,ordinary_rate_legal_enum_map=[dict(Hz=hz,stored_code=raw,ordinal=idx)for hz,raw,idx in RATES],
  positive_timeout_formula='ceil(request * 31250 / 1000)',known_legal_rate_work_request_argument=5,derived_ticks=157,work_consumer_unknown=True)

class Fixture:
 def __init__(self,img,m):
  self.m=m;self.f=DPI(img,m);self.events=[]
  m.stub(M.SCHEDULE_SAVE,effect=lambda c:self.events.append(['save_request'])or 0)
  m.stub(0xe070b80,effect=lambda c:self.events.append(['existing_profile_apply_defer',c.reg('r0')])or 0)
  # Only this previously stubbed legitimate ordinary timeout conversion is now
  # replayed. The downstream scheduling-list/worker service stays stubbed.
  m.stubs.pop(0xe06ff90,None)
  def work(c):
   assert c.reg('r0')==KNOWN_WORK and c.reg('r1')==KNOWN_QUEUE
   self.events.append(['existing_rate_delayed_work_request',c.reg('r2'),c.reg('r3')]);return 0
  m.stub(0xe07db68,effect=work)
 def marker(self,addr):
  m=self.m;return dict(counter_bytes=list(m.uc.mem_read(addr,6)),selector=m.byte(addr+6),flag7=m.byte(addr+7),flag9=m.byte(addr+9))
 def armed(self,addr,selector):
  got=self.marker(addr);assert got==dict(counter_bytes=[0]*6,selector=selector,flag7=1,flag9=1),got;return got
 def snapshot(self):return (self.marker(PROFILE),self.marker(RATE),self.marker(DPI_MARKER),self.m.byte(STAGE_FLAG),list(self.m.uc.mem_read(RATE_ORDINALS,3)))
 def select(self,p):
  old=self.m.byte(M.SETTINGS+4)+1;before=self.snapshot();self.events.clear();self.f.select(p)
  expect=[]if old==p else [['save_request'],['existing_profile_apply_defer',3]];assert self.events==expect and self.f.sensor==[]
  assert self.f.call(0,0x85,[],1)==bytes([p]);assert self.snapshot()[1:]==before[1:]
  return dict(old_profile=old,requested_profile=p,software_events=expect,profile_auxiliary_marker=self.armed(PROFILE,p),other_auxiliary_state_unchanged=True,physical_indication_not_measured=True)
 def table(self,p):
  before=self.snapshot();active=self.m.byte(M.SETTINGS+4)==p-1;self.events.clear();self.f.stage_table(p,(1600,1600,3200,3200));events=list(self.events);sensors=list(self.f.sensor)
  read=self.f.call(1,0x81,[p,6],10);want=bytes([p,2])+b''.join(i.to_bytes(2,'big')for i in(1600,1600,3200,3200));assert read==want
  assert events==([['save_request']]if active else []) and sensors==([(1600,1600)]if active else [])
  if active:mark=self.armed(DPI_MARKER,before[2]['selector'])
  else:mark=self.marker(DPI_MARKER);assert mark==before[2]
  assert self.snapshot()[:2]==before[:2]and self.m.byte(STAGE_FLAG)==before[3]
  return dict(profile=p,selected=active,legal_DPI_table_readback=True,ordinary_save_requests=events,ordinary_DPI_boundary=sensors,auxiliary_marker=mark,stage_extra_flag_unchanged=True,physical_persistence_not_tested=True)
 def stage(self,p,v):
  before=self.snapshot();active=self.m.byte(M.SETTINGS+4)==p-1;self.events.clear();self.f.stage(p,v);events=list(self.events);sensors=list(self.f.sensor)
  assert events==[['save_request']]and sensors==([(3200,3200)]if active else [])
  assert self.f.call(1,0x82,[p],2)==bytes([p,v]);assert self.m.byte(STAGE_FLAG)==1
  assert self.snapshot()[:2]==before[:2]
  return dict(profile=p,selected=active,legal_stage_readback=v,software_events=events,ordinary_DPI_boundary=sensors,auxiliary_marker=self.armed(DPI_MARKER,before[2]['selector']),ordinary_stage_extra_flag=1,physical_indication_not_proven=True)
 def rate(self,p,hz,code,idx,stores=True):
  before=self.snapshot();active=self.m.byte(M.SETTINGS+4)==p-1;old=self.f.call(1,0x80,[p],2)[1];self.events.clear();reply=self.f.call(1,0,[p,code]);events=list(self.events)
  assert reply==bytes([p,code]);rd=self.f.call(1,0x80,[p],2)[1];assert rd==(code if stores else old)
  expect=[['save_request'],['existing_rate_delayed_work_request',157,0]]if stores else [];assert events==expect and self.snapshot()[0]==before[0] and self.snapshot()[2:4]==before[2:4]
  ordinals=list(self.m.uc.mem_read(RATE_ORDINALS,3));want=idx if stores else before[4][p-1];assert ordinals[p-1]==want
  return dict(profile=p,selected=active,requested_Hz=hz,readback_code=rd,stored_requested_code=stores,software_events=events,cached_ordinals=ordinals,rate_auxiliary_marker=self.armed(RATE,want),handler_only_no_work_callback_executed=True)

def replay(img):
 with Arm(img,layout=S.LAYOUT)as m:
  f=Fixture(img,m);profiles=[f.select(p) for p in (1,2,2,1)]
 # Independent fresh initial state for inactive vs active table/marker flows.
 dpi=[]
 for p in (1,2):
  with Arm(img,layout=S.LAYOUT)as m:
   f=Fixture(img,m);assert f.marker(DPI_MARKER)['flag9']==0
   table=f.table(p);stages=[f.stage(p,2),f.stage(p,2)]
   dpi.append(dict(table=table,stage_requests_including_same_stage=stages))
 with Arm(img,layout=S.LAYOUT)as m:
  f=Fixture(img,m);rates=[f.rate(p,hz,code,idx)for p in (1,2)for hz,code,idx in RATES]
  # Ordinary selector0 path known from prior idle/rate work; cached indication
  # still represents older profile value, not request's echoed value.
  m.stub(0xe06ffc8,0);rates.append(f.rate(2,500,2,2,stores=False))
 return dict(profile_cases=profiles,dpi_cases=dpi,rate_cases=rates)

def main():
 for p,want in PINS.items():assert sha((ROOT/p).read_bytes())==want,p
 form=(ROOT/'research/W140-LAB/FactoryForm.cs').read_text('utf-8-sig');protocol=(ROOT/'research/W140-LAB/FactoryProtocol.cs').read_text('utf-8-sig')
 assert 'refresh=Btn(canvas,'in form and '()=>ReadDevice()'in form and 'stage.SelectedIndex=state.Stage-1'in form and 'profile.SelectedIndex=state.Profile-1'in form
 assert 'Rates={500,1000,2000,4000,8000}'in protocol and 'var before=Read(previous.Schema)'in protocol
 im,st=pinned();facts=static(im,st);a=replay(st);b=replay(im);assert a==b
 print(json.dumps(dict(no_device=True,no_physical_MMIO=True,no_firmware_generation=True,plain_known_ordinary_paths_only=True,source_pin_count=len(PINS),static=facts,stock_W134_native_equal=True,profile_select_cases_per_image=4,active_inactive_DPI_table_cases_per_image=2,active_inactive_stage_cases_per_image=4,legal_rate_setting_cases_per_image=10,selector0_no_store_control_per_image=1,evidence=a,
 limitations=['Auxiliary RAM markers/flags are distinct, but their consumer, LED, host notification meaning and physical timing unknown.', 'Actual ordinary positive rate timeout conversion confirmed; lower scheduling request stubbed. 157 requested RTOS ticks is not mouse input delay, actual worker latency, LED duration or evidence of frequency change.', 'Inactive DPI table setter lacks immediate save request in tested path; active panel only reads/edits selected profile, no physical persistence or real bug occurrence proved.', 'No downstream work callback or unknown resource accessed; no actual user device or firmware changes.']),indent=2))
if __name__=='__main__':main()
