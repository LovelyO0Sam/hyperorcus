"""Known ordinary factory-reset template provenance, no reset execution.
Read ONLY previously validated ordinary fields from the exact profile template
reference. No bulk template copy, unknown fields, later reset services, NVM,
protected data or device. Virtual ordinary known-field fixtures are separate
from reset; existing normal select/apply helpers only.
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
 'control-studio-v3/NativeProtocol.cs':'e5da3c8dd1c41c8058f209b9258450607e1a7a6e83a0a6d287c1591642a1adb5',
 'control-studio-v3/NativeCheck.cs':'e42a355a01c408ddcbb8fdb0e10a5fdcf9d883502fe403971d5f96784933d7ae',
 'control-studio-v3/stock-native-audit.py':'c3b6b4d536da414c465e7cfb997cf7a0f902f82f16bee3b8b172c4d58ac9735d',
 'research/W140-LAB/FactoryTests.cs':'1b7a62d4b7b8390b1e8cadbed4f5e74ca190d4e398a6b07d843fe7755d3e7ef8',
 'research/W140-LAB/native-differential.json':'83e1c43db03af8932ae57bed9b047994e448082dc8f04df7be35d34ce5072c9b',
 'research/STOCK-MOUSE-FUNCTION-DETAIL/verify_detail.py':'2fe6625fd0eda39dd26e4bbabf54500ad022a4270d643475b6903e41e6c3a314',
 'research/STOCK-MOTION-QUALITY-DETAIL/verify_motion_quality.py':'a441a243ca0a4305ae96574438856622a9c2fe0f4039dfdea816791bd2943fbe',
 'research/STOCK-BUTTON-TIMING-DETAIL/verify_button_timing.py':'d9fb9c336522c7921a5132bd5fc871c87f1c114d398cda1980141f70c31ad3c6',
 'research/STOCK-PROFILE-SAVE-DETAIL/evidence.json':'5a8cb7668c20bcb4265cf91aadb90f619c2c794726f92b437e61aed832bb42c8',
}
# ONLY named, previously established ordinary fields. Unknown neighboring
# bytes intentionally skipped. Not entire profile bytes or unknown data.
FIELDS=((7,4,'button_delay_bytes'),(0x10,2,'sleep_seconds'),(0x17,2,'rapid_slots'),(0x37,4,'stored_DPI_pair'),(0x3f,2,'stage_count_index'),(0x41,20,'five_DPI_pairs'),(0x55,9,'rate_and_known_features'),(0x5f,1,'known_ordinary_X_extra'))
GETTERS=(0xe06c138,0xe06c150,0xe06c15c,0xe06c168)
TEMPLATE=0xe089260
SPANS=(('older_user_reset_template_copy_prefix_only',0xe0721e4,0xe072202),('known_ordinary_forward_copy',0xe0885fc,0xe088610),('known_DPI_apply_prefix',0xe0708e8,0xe07093a),('known_ordinary_delay_cache_copy',0xe06c108,0xe06c12e),('known_ordinary_curve_profile_flag_getter',0xe06899c,0xe0689c4))
def sha(b):return hashlib.sha256(b).hexdigest()
def static(im,st):
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);out=[]
 for name,a,b in SPANS:
  raw=st.get(a,b-a);assert raw==im.get(a,b-a)and len(raw)==b-a
  out.append(dict(name=name,start=hex(a),end_exclusive=hex(b),comparison_span_not_full_function_length=b-a,sha256=sha(raw),stock_W134_equal=True))
 # Prove only the first already-known ordinary copy boundary of the old UI
 # reset route. Do NOT execute this route or inspect subsequent calls.
 assert 0xe071ffa+2*int.from_bytes(st.get(0xe072014,2),'little')==0xe0721e4
 assert st.u32(0xe07228c)==TEMPLATE and st.u32(0xe072290)==M.SETTINGS and M.PROFILE_STRIDE==0xe9
 def inst(a):
  i=next(d.disasm(st.get(a,4),a,1));return i.mnemonic,i.op_str
 for a,op,operand in ((0xe0721ec,'movs','r2, #0xe9'),(0xe0721f0,'mul','r3, r2, r5'),(0xe0721f8,'adds','r3, #6'),(0xe0721fe,'bl','#0xe0885fc')):assert inst(a)==(op,operand),(hex(a),inst(a))
 # Earlier normal gain state is separate; template proof cannot assign its
 # defaults or imply later reset behavior. Do not examine any other table.
 curve=st.u32(0xe0689c4);cached=st.u32(0xe068c14)
 assert all(not (M.SETTINGS+6<=a<M.SETTINGS+6+3*M.PROFILE_STRIDE)for a in(curve,cached))
 return dict(spans=out,older_reset_source_pointer_linked_to_normal_profile_destination=True,reset_route_never_executed=True,full_profile_copy_never_executed=True,stopped_static_before_subsequent_reset_behavior=True,ordinary_curve_table_and_cached_flag_are_outside_first_profile_copy=True,curve_default_not_established=True)

def get_fields(img,p):
 raw={name:img.get(TEMPLATE+(p-1)*M.PROFILE_STRIDE+off,n) for off,n,name in FIELDS}
 assert all(len(raw[name])==n for _,n,name in FIELDS)
 return raw

def decode(raw,p):
 delay=list(raw['button_delay_bytes']);sleep=int.from_bytes(raw['sleep_seconds'],'little');rapid=list(raw['rapid_slots'])
 count,stage=raw['stage_count_index'];pairs=list(struct.iter_unpack('<HH',raw['five_DPI_pairs']));xy=struct.unpack('<HH',raw['stored_DPI_pair'])
 rate,ms,snap,ripple,hyper,separate,lod,angle,tracking=raw['rate_and_known_features']
 assert count==5 and stage==1 and len(pairs)==count and tuple(pairs[stage])==xy
 assert (sleep,delay,rapid)==(60,[0,2,20,20],[0,0]);assert tuple(pairs)==((400,400),(800,800),(1600,1600),(3200,3200),(6400,6400))
 assert (rate,ms,snap,ripple,hyper,separate,lod,angle,tracking)==(1,1,0,0,0,0,1,0,0)
 assert raw['known_ordinary_X_extra']==b'\0'
 return dict(profile_template=p,only_known_fields_hash=sha(b''.join(raw[name]for _,_,name in FIELDS)),sleep_seconds=sleep,button_delay_bytes_prepress_prerelease_postpress_postrelease=delay,
  derived_delay_ticks=[(n*31250+999)//1000 for n in delay],rapid_slots=rapid,stored_effective_DPI_pair=list(xy),stage_count=count,stage_UI_index=stage+1,DPI_stage_pairs=[list(q)for q in pairs],rate_code=rate,rate_UI_Hz=1000,
  ordinary_flags=dict(motion_sync=ms,angle_snap=snap,ripple=ripple,hyper=hyper,separate_XY=separate,tracking=tracking),LOD_code=lod,LOD_UI_label_mm='1.0',angle_signed=angle,known_extra_X_correction=0,
  curve_table_default_unknown=True,physical_factory_reset_not_run=True)

def defaults_fixture(img,m,p):
 # Explicitly seed only proven named normal fields into virtual RAM.
 # It is NOT native reset or a whole-profile copy; no real device.
 raw=get_fields(img,p)
 for off,n,name in FIELDS:m.uc.mem_write(M.SETTINGS+(p-1)*M.PROFILE_STRIDE+off,raw[name])
 return decode(raw,p)

def check_getters(f,p,default):
 expected=[(1,0x80,2,[p],bytes([p,default['rate_code']])),(1,0x82,2,[p],bytes([p,default['stage_UI_index']])),(1,0x88,2,[p],bytes([p,default['LOD_code']])),(1,0x94,2,[p],bytes([p,default['angle_signed']])),(0,0x87,3,[p],bytes([p,0,default['sleep_seconds']])),(0,0x9a,3,[p],bytes([p,*default['rapid_slots']]))]
 for op,key in ((4,'angle_snap'),(9,'motion_sync'),(10,'ripple'),(11,'hyper'),(13,'separate_XY'),(19,'tracking')):expected.append((1,op+128,2,[p],bytes([p,default['ordinary_flags'][key]])))
 expected.append((1,0x81,10,[p,6],bytes([p,5])+b''.join(v.to_bytes(2,'big')for pair in default['DPI_stage_pairs']for v in pair)))
 for g,op,n,args,r in expected:assert f.call(g,op,args,n)==r,(g,op,p)
 return len(expected)

def replay(img):
 with Arm(img,layout=S.LAYOUT)as m:
  f=DPI(img,m);f.stage_table(1,(45000,45000));m.uc.mem_write(M.SETTINGS+7,bytes([1,3,5,7]));m.run(0xe06c108);assert f.call(0,26,[1,1,1])==b'\x01\x01\x01'
  assert f.scale(1,-1)==(1,-1);before=f.coeff();assert before==(1,9,8,9,8,1,-1)
  data=defaults_fixture(img,m,2);count=check_getters(f,2,data);assert count==13
  def delays():return [m.run(g)for g in GETTERS]
  assert delays()==[1,3,5,7]
  f.select(2);assert f.coeff()==before and delays()==[1,3,5,7]
  assert f.call(0,0x9a,[2],3)==b'\x02\x00\x00';assert f.call(1,0x80,[2],2)==b'\x02\x01'
  f.full_apply_prefix();assert f.sensor==[(800,800)] and f.resolved()==(800,800)and f.coeff()==(0,1,1,1,1,0,0)and delays()==[1,3,5,7]
  after=f.coeff();m.run(0xe06c108);assert delays()==[0,2,20,20]
  a=dict(known_template_fields_fixture_only=True,validated_lawful_getters=count,ordinary_high_CPI_ratio_carry_before=list(before),after_index_change_same_ratio_carry=True,ordinary_apply_prefix_DPI=[800,800],after_ordinary_apply_prefix_ratio_carry=list(after),old_button_delay_cache_retained_until_explicit_cache_copy=True,
   selected_profile_Rapid_and_rate_GET_show_template_values_before_full_hardware_apply=True,button_delay_cache_after_known_explicit_copy=delays(),no_physical_rate_sleep_button_state_reset=True,full_profile_apply_not_run=True)
 with Arm(img,layout=S.LAYOUT)as m:
  f=DPI(img,m);f.stage_table(1,(3200,3200));m.run(0xe068c98,45000,20000);assert f.scale(1,-1)==(1,-1)
  defaults_fixture(img,m,2);f.select(2);f.full_apply_prefix();assert f.resolved()==(45000,20000)and f.coeff()==(1,9,8,1,1,0,0)and f.sensor==[(40000,20000)]
  after=list(f.coeff());f.sensor.clear();m.run(0xe068cb8);assert f.resolved()==(800,800)and f.coeff()==(0,1,1,1,1,0,0)and f.sensor==[(800,800)]
  b=dict(known_template_fields_fixture_only=True,existing_temporary_DPI_override_held_through_selected_template_apply=True,override_effective_pair=[45000,20000],override_ordinary_sensor_callback=[40000,20000],override_ratio_carry_after_apply=after,known_ordinary_override_clear_restores_template_pair=[800,800],actual_reset_and_physical_button_release_not_executed=True)
 return dict(ordinary_selected_template_apply=a,ordinary_temporary_override_control=b)

def main():
 for p,want in PINS.items():assert sha((ROOT/p).read_bytes())==want,p
 prot=(ROOT/'control-studio-v3/NativeProtocol.cs').read_text('utf-8-sig');mock=(ROOT/'control-studio-v3/NativeCheck.cs').read_text('utf-8-sig');factory=(ROOT/'research/W140-LAB/FactoryTests.cs').read_text('utf-8-sig')
 assert 'case "reset":'in prot and 'NativeCall(0,13,1,p)'in prot and 'case "reset":ok=true'in prot
 assert 'Sleep=600;Flags=new bool[6];Speed=0;X=new[]{400,800,1600}'in mock and '"no factory reset"'in factory
 im,st=pinned();facts=static(im,st);rows=[]
 for p in (1,2,3):
  one=get_fields(st,p);two=get_fields(im,p);assert one==two;rows.append(decode(one,p))
 a=replay(st);b=replay(im);assert a==b
 print(json.dumps(dict(no_device=True,no_MMIO=True,no_firmware_output=True,reset_never_executed=True,full_default_table_not_read_or_copied=True,source_pin_count=len(PINS),static=facts,ordinary_template_field_records=rows,stock_W134_equal_for_named_template_fields_and_replay=True,old_UI_mock_defaults_are_NOT_original_template=True,old_studio_mock_sleep_seconds=600,old_studio_mock_stage_count=3,old_studio_mock_motion_sync_flag=0,current_W140_factory_reset_refused=True,ordinary_apply_cases_per_image=2,ordinary_getters_per_image=13,evidence=a,
 unknown=['No full factory reset executed; later reset service, actual save, boot/reboot values and initial global active profile unknown.', 'Separate ordinary curve table and cached flag outside first profile copy; its default/reset behavior and actual input smoothing unknown.', 'Template labels not physical CPI or LOD; rate/idle/button delayed state hardware apply, old pending inputs, actual latency and user current configuration unverified.']),indent=2))
if __name__=='__main__':main()

