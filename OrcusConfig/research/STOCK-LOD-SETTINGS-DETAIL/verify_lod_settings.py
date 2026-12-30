"""Scoped ordinary factory LOD/feature application lineage. No device I/O.
Known W140 legal settings only. No lower sensor callbacks executed; no register
access or search of protected/unknown functions. Exact known stock and W134.
"""
from pathlib import Path
import sys,json,hashlib
HERE=Path(__file__).resolve().parent;R=HERE.parent;ROOT=R.parent
sys.path.insert(0,str(R/'W145-LAB'))
from audit import Arm,S,pinned,DESC,CONF
from ORCUS import mouse as M
sys.path.insert(0,str(R/'STOCK-MOUSE-FUNCTION-DETAIL'))
from verify_detail import DPI
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
PINS={
 'research/W140-LAB/FactoryProtocol.cs':'d712f909577bca11f920089c4845d1931a9cfe0cebe46f438d9d0713b0b85298',
 'research/W140-LAB/FactoryForm.cs':'2e4b2e15c9c08b5b4e1c71105e518c0306bd08b2bba5bd10a07220e2700bdc0c',
 'research/W140-LAB/native_differential.py':'16aea710cf61a9f43581bb5c361a0f2fc38665c60f7748137721e0ac5a752ca5',
 'research/W140-LAB/native-differential.json':'83e1c43db03af8932ae57bed9b047994e448082dc8f04df7be35d34ce5072c9b',
 'research/STOCK-MOUSE-FUNCTION-DETAIL/verify_detail.py':'2fe6625fd0eda39dd26e4bbabf54500ad022a4270d643475b6903e41e6c3a314',
 'research/STOCK-MOTION-QUALITY-DETAIL/REPORT.md':'172dd75b9cd9d0c3abcbf6961d90d6370471066113cc37369f578a2df5bdad6f',
 'research/STOCK-IDLE-LIFECYCLE-DETAIL/REPORT.md':'d53564c87cde9ca12a64b27fc819ab352d41e466197fa0c3a9364daef54a350d',
 # Older audit pinned as provenance only; not run or expanded here.
 'phase_orcus_native_lod_bank_audit.py':'0ebfaa48e8eda3d47cf3e1e5f083846b05cd6c615450dbb8bf3d4d0a53b72538',
}
LODS=((0x87,'0.7',1),(1,'1.0',2),(0x13,'1.3',4),(0x15,'1.5',5),(0x17,'1.7',3))
FEATURES={4:('snap',0x57,0x1f),8:('lod',0x5b,0x1b),9:('motion_sync',0x56,0x17),10:('ripple',0x58,0x23),20:('angle',0x5c,0x27)}
# Profiles and ordinary RAM markers, not sensor register addresses. Marker
# consumer semantics are intentionally unknown. Track only actual stores.
LOD_MARKER=0x2300bb1c;TRACK_MARKER=0x2300bb10
SPANS=(
 ('ordinary_angle_snap_set_route',0xe070ff0,0xe071032,'N'),
 ('ordinary_LOD_mode4_set_route',0xe071106,0xe071186,'N'),
 ('ordinary_LOD_read_route',0xe071186,0xe07119e,'N'),
 ('ordinary_motion_sync_set_route',0xe07119e,0xe0711dc,'N'),
 ('ordinary_ripple_set_route',0xe071210,0xe07124e,'N'),
 ('ordinary_signed_angle_set_route',0xe071966,0xe0719b2,'N'),
 ('ordinary_tracking_enable_prefix',0xe0715f4,0xe071650,'N/B'),
 ('ordinary_tracking_disable_prefix',0xe071668,0xe0716a4,'N/B'),
 ('ordinary_tracking_2k_inactive_return_branch',0xe0716a4,0xe0716c2,'N'),
 ('selected_profile_feature_apply_prefix_extension',0xe07093a,0xe0709a6,'N/B'),
 ('normal_mode4_init_feature_apply_extension',0xe07290a,0xe072992,'N'),
)

def sha(b):return hashlib.sha256(b).hexdigest()
def static(im,st):
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);out=[]
 for name,a,b,grade in SPANS:
  s=st.get(a,b-a);assert s==im.get(a,b-a) and len(s)==b-a,name
  out.append(dict(name=name,start=hex(a),end_exclusive=hex(b),comparison_span_not_function_length=b-a,grade=grade,stock_W134_equal=True,sha256=sha(s)))
 for op,want in {4:0xe070ff0,8:0xe07104a,9:0xe07119e,10:0xe071210,19:0xe0715f4,20:0xe071966}.items():
  assert 0xe070c84+2*int.from_bytes(st.get(0xe070c84+op*2,2),'little')==want
 assert st.u32(0xe07120c)==LOD_MARKER and st.u32(0xe07189c)==TRACK_MARKER
 assert LOD_MARKER != TRACK_MARKER
 def inst(a):
  i=next(d.disasm(st.get(a,4),a,1));return i.mnemonic,i.op_str
 for a,v in ((0xe071124,'r0, [r1, #0x5b]'),(0xe07100a,'r1, [r2, #0x57]'),(0xe0711b8,'r0, [r2, #0x56]'),(0xe07122a,'r0, [r2, #0x58]'),(0xe07197e,'r2, [r3, #0x5c]'),(0xe071616,'r6, [r3, #0x5d]'),(0xe07167c,'r0, [r3, #0x5d]')):
  assert inst(a)==('strb.w',v),(hex(a),inst(a))
 for a in (0xe07094c,0xe070962,0xe070978,0xe07098e,0xe0709a4,0xe072920,0xe072938,0xe072950,0xe072968,0xe072980):assert inst(a)[0]=='blx'
 return dict(spans=out,known_dispatch_anchors=6,known_profile_store_anchors=7,known_feature_apply_callback_sites=10,ordinary_RAM_marker_records_distinct=True)

class Fixture:
 def __init__(self,img,m):
  self.img=img;self.m=m;self.f=DPI(img,m);self.events=[];self.return_value=1
  m.stub(M.SCHEDULE_SAVE,effect=lambda c:self.events.append(['save_request'])or 0)
  for _,(name,_,offset) in FEATURES.items():
   m.stub(img.u32(DESC+offset)&~1,effect=lambda c,name=name:self.events.append([name,c.reg('r0')&255])or self.return_value)
  for offset,name in [(0x3,'ordinary_init_boundary'),(0x2b,'ordinary_init_tail_boundary'),(0x4b,'ordinary_rebind_boundary')]:
   m.stub(img.u32(DESC+offset)&~1,effect=lambda c,name=name:self.events.append([name])or 1)
  self.f.stage_table(1,(3200,3200));self.f.stage_table(2,(3200,3200))
  self.events.clear()
 def profile(self,p):return M.SETTINGS+(p-1)*M.PROFILE_STRIDE
 def marker(self,addr):
  m=self.m;return dict(counters_zero=bytes(m.uc.mem_read(addr,6))==bytes(6),selector=m.byte(addr+6),flag7=m.byte(addr+7),flag9=m.byte(addr+9))
 def write(self,p,op,v):
  m=self.m;f=self.f;other=self.profile(3-p);before=bytes(m.uc.mem_read(other,M.PROFILE_STRIDE));before_desc=m.u32(CONF+4);active=m.byte(M.SETTINGS+4)==p-1
  self.events.clear();reply=f.call(1,op,[p,v]);events=list(self.events);name,offset,_=FEATURES[op]
  assert reply==bytes([p,v]);assert bytes(m.uc.mem_read(other,M.PROFILE_STRIDE))==before;assert m.u32(CONF+4)==before_desc==DESC
  assert m.byte(self.profile(p)+offset)==v
  assert f.call(1,op+0x80,[p],2)==bytes([p,v]);assert not self.events[len(events):]
  callbacks=[[name,v]]if active else []
  assert events==([['save_request']]+callbacks if op==20 else callbacks+[['save_request']]),(p,op,v,events)
  row=dict(profile=p,selected=active,setting=name,value=v,stored_and_readback=v,ordinary_lower_callback_fixture=callbacks,software_events=events,other_profile_unchanged=True,descriptor_unchanged=True,lower_return_fixture=self.return_value)
  if op==8:
   code,label,marker=next(t for t in LODS if t[0]==v);state=self.marker(LOD_MARKER)
   assert state==dict(counters_zero=True,selector=marker,flag7=1,flag9=1)
   row.update(UI_label_mm=label,ordinary_auxiliary_marker=state,marker_role_unknown=True)
  return row
 def expect(self,p):
  return [[name,self.m.byte(self.profile(p)+offset)] for name,offset,_ in (FEATURES[k]for k in (9,8,10,20,4))]
 def select_apply(self,p):
  f=self.f;m=self.m;self.events.clear();self.f.select(p);assert self.events==[['save_request']],self.events
  assert m.byte(M.SETTINGS+4)==p-1
  after_selection=list(self.events);self.events.clear();f.sensor.clear()
  m.ends.add(0xe0709a6);m.run(0xe0708e8);m.ends.remove(0xe0709a6)
  assert m.reg('pc')==0xe0709a6 and self.events==self.expect(p)
  assert f.sensor==[(3200,3200)]
  return dict(profile=p,select_events=after_selection,selected_profile_prefix_callbacks=list(self.events),DPI_callback=list(f.sensor),full_apply_not_completed=True)
 def init_rebind(self,p):
  f=self.f;m=self.m;self.events.clear();f.sensor.clear();assert m.run(0xe0728c4,4)==1
  assert self.events==[['ordinary_init_boundary']]+self.expect(p)+[['ordinary_init_tail_boundary']],self.events
  a=list(self.events);assert f.sensor==[(3200,3200)];self.events.clear();f.sensor.clear()
  assert m.run(0xe072a20,4)==1 and self.events==[['ordinary_rebind_boundary']] and f.sensor==[]
  return dict(profile=p,mode4_init_boundary_and_callbacks=a,mode4_rebind_prefix_boundaries=list(self.events),physical_rebind_callback_stubbed=True)
 def inactive_tracking(self,p,v):
  # The existing legal 2K inactive-profile software branch only. No actual
  # mode service visited; preserve Hyper off as normal fixture.
  f=self.f;m=self.m;assert m.byte(M.SETTINGS+4)!=p-1
  self.events.clear();assert f.call(1,0,[p,32])==bytes([p,32]);assert f.call(1,0x80,[p],2)==bytes([p,32]);assert m.byte(self.profile(p)+0x59)==0
  self.events.clear();assert f.call(1,19,[p,v])==bytes([p,v]);events=list(self.events)
  assert events==[['save_request']];assert f.call(1,0x93,[p],2)==bytes([p,v]);assert m.byte(self.profile(p)+0x5d)==v
  state=self.marker(TRACK_MARKER);assert state==dict(counters_zero=True,selector=3 if v else 1,flag7=1,flag9=1)
  return dict(profile=p,selected=False,tracking=v,stored_and_readback=v,software_events=events,separate_auxiliary_marker=state,actual_driver_mode_not_executed=True)
 def active_tracking_prefix(self,p,v):
  # Deliberate stop BEFORE any unverified ordinary mode service. Do not
  # interpret the in-memory request bytes as a completed reply or force a
  # mode. Two independent fixtures run by caller; no artificial continuation.
  f=self.f;m=self.m;assert m.byte(M.SETTINGS+4)==p-1;assert m.u32(CONF+4)==DESC
  self.events.clear();assert f.call(1,0,[p,128])==bytes([p,128]);assert f.call(1,0x80,[p],2)==bytes([p,128]);assert m.byte(self.profile(p)+0x59)==0
  self.events.clear();stop=0xe071650 if v else 0xe0716a4;m.ends.add(stop)
  try:f.call(1,19,[p,v]) # helper seeds legal in-memory request; reply intentionally discarded
  finally:m.ends.remove(stop)
  assert m.reg('pc')==stop and self.events==[] and m.byte(self.profile(p)+0x5d)==v
  state=self.marker(TRACK_MARKER);assert state==dict(counters_zero=True,selector=3 if v else 1,flag7=1,flag9=1)
  return dict(profile=p,selected=True,tracking_requested=v,stored_before_stop=v,stop_before_unknown_mode_service_or_dispatch=hex(stop),software_events_before_stop=[],auxiliary_marker=state,handler_not_completed=True,no_successful_readback_claim=True)

def replay(img):
 rows=[];applies=[];lifecycle=[];tracking=[]
 with Arm(img,layout=S.LAYOUT)as m:
  f=Fixture(img,m)
  for p,order in ((1,LODS),(2,tuple(reversed(LODS)))):
   for code,_,_ in order:rows.append(f.write(p,8,code))
   for op in (4,9,10):
    for val in ((0,1) if p==1 else (1,0)):rows.append(f.write(p,op,val))
   for val in ((0,30,226) if p==1 else (226,0,30)):rows.append(f.write(p,20,val))
  # Return0 vs1 at known ordinary callback boundary has no established
  # hardware success/failure meaning; identical legal storage/readback.
  f.return_value=0
  for op,v in ((8,0x17),(9,1),(10,1),(4,1),(20,226)):rows.append(f.write(1,op,v))
  f.return_value=1
  applies.append(f.select_apply(2));lifecycle.append(f.init_rebind(2))
  applies.append(f.select_apply(1));lifecycle.append(f.init_rebind(1))
  for v in (1,0):tracking.append(f.inactive_tracking(2,v))
 # Each active prefix in a fresh baseline fixture, never resume partial call.
 for v in (1,0):
  with Arm(img,layout=S.LAYOUT)as m:
   f=Fixture(img,m);tracking.append(f.active_tracking_prefix(1,v))
 return dict(legal_feature_store_readback_cases=rows,profile_apply_cases=applies,mode_init_rebind_cases=lifecycle,tracking_cases=tracking)

def main():
 for path,want in PINS.items():assert sha((ROOT/path).read_bytes())==want,path
 protocol=(ROOT/'research/W140-LAB/FactoryProtocol.cs').read_text('utf-8-sig');form=(ROOT/'research/W140-LAB/FactoryForm.cs').read_text('utf-8-sig')
 assert 'Lods={0x87,1,0x13,0x15,0x17}'in protocol and 'Tracking mode (factory)'in protocol
 assert all(f'"{label} mm"'in form for _,label,_ in LODS)
 assert 'before.Sensor==4' in protocol
 im,st=pinned();facts=static(im,st);a=replay(st);b=replay(im);assert a==b
 print(json.dumps(dict(no_device=True,no_physical_mmio=True,no_firmware_output=True,known_plain_ordinary_scoped_only=True,source_pins=len(PINS),static=facts,stock_W134_native_equal=True,ordinary_lower_callbacks_all_stubbed=True,feature_store_readback_cases_per_image=len(a['legal_feature_store_readback_cases']),profile_apply_prefix_cases_per_image=len(a['profile_apply_cases']),mode_init_rebind_cases_per_image=len(a['mode_init_rebind_cases']),inactive_tracking_completed_cases_per_image=2,active_tracking_prefix_not_completed_cases_per_image=2,evidence=a,
 limitations=['Five LOD UI labels and legal factory stored values only; no actual millimetres, intermediate 0.1mm support or new register operations.', 'Auxiliary RAM markers are separate; their consumption/display/meaning is not assigned.', 'Native CPU replay records software callback requests, not actual sensor apply result, internal exposure, tracking mode or physical smoothing.', 'Active tracking route stopped before unverified mode service/dispatch; no full mode transition, real HID, hardware validation or full firmware decompilation.']),indent=2))
if __name__=='__main__':main()
