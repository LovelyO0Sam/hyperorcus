"""Ordinary source configuration lineage and button state-machine index.
No physical HID, MMIO, device access, firmware generation or protected analysis.
Only known W135 ordinary legal DPI/stage/profile commands in virtual RAM;
ordinary sensor/config callback boundary is a stub, not a physical CPI result.
"""
from pathlib import Path
import sys,struct,json,hashlib
HERE=Path(__file__).resolve().parent;R=HERE.parent
sys.path.insert(0,str(R/'W145-LAB'))
from audit import Arm,S,pinned,one,instructions,DESC,CONF
from ORCUS import mouse as M
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
PINS={
 'STOCK-FUNCTION-MAP-MOUSE/functions.json':'5c3e4124dd13c3c7623a2cffbbbb26deafbb39351156b5cd3f41daae15f941aa',
 'W135-LAB/native_differential.py':'16aea710cf61a9f43581bb5c361a0f2fc38665c60f7748137721e0ac5a752ca5',
 'W135-LAB/FactoryProtocol.cs':'e380dba461da0b531c571d0827b1d6cdad7d15eca69287ed7c4350d0c52b0d15',
 'W135-LAB/native-differential.json':'83e1c43db03af8932ae57bed9b047994e448082dc8f04df7be35d34ce5072c9b',
 'W145-LAB/audit.py':'32f4c7486e81ab2dd1bb6c3297c1f2822edc5e032c8e4d1a2bd70fe8b095c0d5',
 'W145-LAB/evidence.json':'16e8b40d0cfcd257505ae2fbd6303631d344ece3a65d85f0ac7abd37d0ce9e87',
 'W146-LAB/check146.py':'0e123bb2b67525dc47d0a3ef1a1e11012a434e4a20c331fa73ff73de4d1be691',
 'W146-LAB/evidence.json':'3b34a3bf6874f7805909b6dde960932e47165a7fcd81025bd24c2042c34a3078',
}
# Only plain, explicitly identified ordinary code. These spans are reference
# prefixes or scoped proven subpaths, NOT complete function lengths.
ENTRIES=[
 ('effective_DPI_resolver',0xe06893c,0x4e,'N','profile index, output X/Y pointers','temporary ordinary override else cached selected profile pair; both zero -> default1600','alternate profile pair flag name unknown'),
 ('ordinary_DPI_preparation',0xe0689c8,0x8e,'N','profile index and four output pointers','resolve effective DPI and optional preparation scale','only ordinary default optional flag path replayed; alternate condition semantics unknown'),
 ('ordinary_profile_optional_flag',0xe06899c,0x28,'S','profile index','ordinary per-profile flag read','meaning/source not assigned'),
 ('ordinary_DPI_apply',0xe068c18,0x72,'N','active ordinary profile and known mode descriptor','compute effective pair; set software coefficient then ordinary sensor callback','physical callback outcome/generation not proved'),
 ('axis_coefficient_configure',0xe0730bc,0xca,'N','ordinary requested X/Y and output pair pointers','mode4 clamp40000 per axis; GCD reduced ratios; residual reset','mode2 static cap not tested as supported current path'),
 ('temporary_DPI_override_set',0xe068c98,0x12,'N','ordinary temporary X/Y pair','store temporary pair and enable then DPI apply','exact user UI mapping name not independently confirmed'),
 ('temporary_DPI_override_clear',0xe068cb8,0x0a,'N','ordinary mapped release boundary','disable temporary pair then DPI apply','physical release delivery not observed'),
 ('ordinary_full_profile_apply_prefix',0xe0708e8,0x52,'N','selected profile with stored stage table','refresh selected stage effective pair and apply','test stops after ordinary DPI callback; other apply routes not run'),
 ('ordinary_button_edge_state',0x23001e20,0x1a0,'S','ordinary button index/edge-related state','uses native per-button record, profile gates, maps ordinary press/release, schedules continuation','exact physical level/pin and debounce time units unknown'),
 ('ordinary_button_continuation_state',0x23001fe0,0x172,'S','ordinary indexed button state and event input','deferred transition handling, mapped press/release/rearm','callback delivery/scheduler and physical time unknown'),
 ('ordinary_button_continuation_schedule',0x23001c60,0x22,'B','ordinary button identifier and native timing result','selects continuation callback or ordinary scheduling branch','opaque helper details and exact user time semantics unknown'),
 ('ordinary_button_signal_wrapper_a',0x230021c2,0x0a,'S','ordinary descriptor-derived button id / edge state','known direct button-edge state call boundary','mid-function anchor only; not counted as independent function'),
 ('ordinary_button_signal_wrapper_b',0x23002292,0x06,'S','ordinary button edge state','known direct button-edge state call boundary','mid-function anchor only; not counted as independent function'),
]
def sha(b):return hashlib.sha256(b).hexdigest()
def sx(x):return x-(1<<32)if x&(1<<31)else x

def scoped_static(im,stock):
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS); out=[]
 def raw(image,a,n):return image.get(S.flash_source(a)if a>=0x23000000 else a,n)
 def inst(a):
  i=next(d.disasm(raw(stock,a,4),a,1));return i.mnemonic,i.op_str
 for name,a,n,grade,inp,ret,unknown in ENTRIES:
  b=raw(stock,a,n);w=raw(im,a,n);assert len(b)==n==len(w);assert b==w,name
  out.append(dict(name=name,address=hex(a),comparison_span_not_function_length=n,grade=grade,inputs=inp,outputs=ret,unknown=unknown,
   stock_W134_equal=True,span_sha256=sha(b),independent_entry=not name.startswith('ordinary_button_signal_wrapper')))
 for a,b in {0xe0689da:0xe06893c,0xe068abc:0xe06893c,0xe068c50:0xe0689c8,0xe068c6a:0xe0730bc,
   0xe070936:0xe068c18,0xe070e3e:0xe068c18,0xe070fb0:0xe068c18,0xe072906:0xe068c18,
   0xe06b3aa:0xe068c98,0xe06b3b0:0xe068cb8,0x23001ed4:0x230027f0,0x23001f7c:0x230027f0,
   0x2300205a:0x230027f0,0x230020e8:0x230027f0,0x2300213c:0x230027f0,
   0x23001eec:0x23001c60,0x23001f04:0x23001c60,0x23001f96:0x23001c60,0x23001fac:0x23001c60,
   0x2300206a:0x23001c60,0x23002102:0x23001c60,0x2300214e:0x23001c60,
   0x230021c4:0x23001e20,0x2300223c:0x23001e20,0x23002292:0x23001e20,0x230022e8:0x23001e20}.items():
  assert inst(a)==('bl',f'#{b:#x}'),(hex(a),inst(a),hex(b))
 # Each of the previously mapped plain axis_scale data references appears in
 # the known ordinary coefficient writer's literal table too. This is only
 # equality of known local references, not a broad new investigation.
 pairs=((0xe072d44,0xe07318c),(0xe072d48,0xe073194),(0xe072d4c,0xe073190),(0xe072d50,0xe073198),
        (0xe072d54,0xe0731a0),(0xe072d58,0xe07319c),(0xe072d5c,0xe0731a4))
 assert all(stock.u32(a)==stock.u32(b)for a,b in pairs)
 assert stock.u32(0xe07299c)==stock.u32(0xe073188) # mode4 ordinary selected mode tag
 assert int.from_bytes(stock.get(DESC+1,2),'little')==40000
 assert inst(0xe0730c0)==('movw','r5, #0x7530')and inst(0xe0730c6)==('movw','r4, #0x9c40')
 assert inst(0xe0730ca)==('cmp','r6, #2')
 # Original ordinary mapped button event arguments just before known dispatch.
 for a,v in ((0x23001ed0,1),(0x23001f7a,0),(0x23002058,1),(0x230020e4,0)):
  assert inst(a)==('movs',f'r1, #{v}')
 assert inst(0x23002138)==('mov','r1, r8')
 # Eight existing paired code pointers (ordinary button callback references),
 # not a claim about physical pin identity or every possible mapping action.
 ptr_pairs=((0xe06a218,0xe06a220),(0xe06a34c,0xe06a354),(0xe06a39c,0xe06a3a4),(0xe06a3ec,0xe06a3f4),
            (0xe06a448,0xe06a44c),(0xe06a4a0,0xe06a4a4),(0xe06a4f8,0xe06a4fc),(0xe06a550,0xe06a554))
 assert all(stock.u32(a)==0x23001fe1 and stock.u32(b)==0x23001e21 for a,b in ptr_pairs)
 coeff=list(instructions(stock,0xe0730bc,0xca));assert not any('basepri' in op or 'primask' in op for _,_,op in coeff)
 return dict(entries=out,independent_new_entries=sum(e['independent_entry']for e in out),mid_function_anchors=2,
  ordinary_direct_branch_anchors_verified=26,shared_coefficient_literal_pairs=7,ordinary_callback_pointer_pairs=8,
  ordinary_mode4_cap_descriptor_and_coefficient_writer=40000,mode2_static_conditional_cap=30000,mode2_not_tested_as_legal_current_mode=True,
  coefficient_writer_no_encompassing_mask_in_body=True,caller_real_sched_interleavings_unknown=True,
  button_dispatch_constant_press_sites=2,constant_release_sites=2,dynamic_state_site=1,physical_debounce_not_measured=True)

class DPI:
 def __init__(self,image,m,callback_ret=1):
  self.image=image;self.m=m;self.sensor=[];self.callback_ret=callback_ret
  self.en,self.dx,self.nx,self.rx,self.dy,self.ny,self.ry=[image.u32(a)for a in range(0xe072d44,0xe072d60,4)]
  for offset in (3,0x17,0x1b,0x23,0x27,0x1f,0x2b,0x4b):m.stub(image.u32(DESC+offset)&~1,value=1)
  m.stub(image.u32(DESC+0x13)&~1,effect=lambda c:self.sensor.append((c.reg('r0'),c.reg('r1')))or self.callback_ret)
  # Explicit normal save/scheduling/services and mode init callback fixtures.
  # Do not execute any platform/sensor service beyond known ordinary path.
  for p in (M.SCHEDULE_SAVE,0xe06ff90,0xe06ffc8,0xe0802d0,0xe070b80,0xe06f1f0,0xe0804e8):m.stub(p,value=1 if p==0xe06ffc8 else 0)
  m.uc.mem_write(M.SETTINGS+4,b'\0')
  for p in range(2):m.uc.mem_write(M.SETTINGS+p*M.PROFILE_STRIDE+0x3f,b'\1\0')
  # W135's known initial ordinary profile data: no physical persistence.
  assert m.run(0xe0728c4,4)==1 and m.u32(CONF+4)==DESC and self.sensor==[(1600,1600)]
  assert self.coeff()==(0,1,1,1,1,0,0)
 def coeff(self):
  m=self.m;return(m.byte(self.en),m.u32(self.nx),m.u32(self.dx),m.u32(self.ny),m.u32(self.dy),sx(m.u32(self.rx)),sx(m.u32(self.ry)))
 def resolved(self):
  self.m.run(0xe06893c,self.m.byte(M.SETTINGS+4),0x23022000,0x23022002)
  return struct.unpack('<HH',self.m.uc.mem_read(0x23022000,4))
 def call(self,group,op,payload,n=None):
  # Known legal W135 in-memory ordinary UI fixture only. Never send any HID.
  m=self.m;q=bytearray(64);q[0]=0xa0;q[2]=2;q[3:6]=bytes([len(payload)if n is None else n,group,op]);q[6:6+len(payload)]=bytes(payload)
  m.uc.mem_write(M.PACKET,bytes(q));self.sensor.clear();m.calls.clear();m.run(M.GROUP1 if group else 0xe071fe8)
  r=bytes(m.uc.mem_read(M.PACKET,64));assert r[0]==0xa0 and r[2]==2 and r[4:6]==bytes([group,op]);return r[6:6+r[3]]
 def separate(self,p):assert self.call(1,13,[p,1])==bytes([p,1])
 def stage_table(self,p,xy):
  raw=b''.join(v.to_bytes(2,'big')for v in xy);payload=bytes([p,len(xy)//2])+raw+bytes(24-len(raw));assert self.call(1,1,payload,26)==payload
 def stage(self,p,v):assert self.call(1,2,[p,v])==bytes([p,v])
 def select(self,p):assert self.call(0,5,[p])==bytes([p])
 def full_apply_prefix(self):
  m=self.m;self.sensor.clear();m.ends.add(0xe07093a);m.run(0xe0708e8);m.ends.remove(0xe07093a);assert m.reg('pc')==0xe07093a
 def scale(self,x,y):
  self.m.run(0xe072c60,x&0xffffffff,y&0xffffffff,0x23022000,0x23022002);return struct.unpack('<hh',self.m.uc.mem_read(0x23022000,4))
 def mark(self,name,resolved,cb,coeff):
  assert self.resolved()==resolved,(name,self.resolved(),resolved)
  assert self.sensor==cb,(name,self.sensor,cb)
  assert self.coeff()==coeff,(name,self.coeff(),coeff)
  return dict(case=name,active_profile_index=self.m.byte(M.SETTINGS+4),effective_software_pair=list(resolved),
     ordinary_sensor_callback_arguments=[list(x)for x in cb],scale_enable=coeff[0],x_ratio=list(coeff[1:3]),y_ratio=list(coeff[3:5]),carry_xy=list(coeff[5:]),
     actual_sensor_cpi_or_apply_success_measured=False)

def normal(image):
 with Arm(image,layout=S.LAYOUT)as m:
  f=DPI(image,m);rows=[]
  f.separate(1);rows.append(f.mark('separate_XY_preference_only',(1600,1600),[],(0,1,1,1,1,0,0)))
  f.stage_table(1,(3200,1600,45000,50000,40000,41000));rows.append(f.mark('active_table_initial_stage',(3200,1600),[(3200,1600)],(0,1,1,1,1,0,0)))
  f.stage(1,2);rows.append(f.mark('active_both_above_cap',(45000,50000),[(40000,40000)],(1,9,8,5,4,0,0)))
  assert f.scale(1,-1)==(1,-1) and f.coeff()[-2:]==(1,-1)
  f.stage(1,2);rows.append(f.mark('same_stage_explicit_reapply_resets_carry',(45000,50000),[(40000,40000)],(1,9,8,5,4,0,0)))
  f.stage(1,3);rows.append(f.mark('active_exact_cap_and_other_axis_above',(40000,41000),[(40000,40000)],(1,1,1,41,40,0,0)))
  assert f.scale(1,-1)==(1,-1);prior=f.coeff();assert prior[-2:]==(0,-1)
  f.separate(2);assert f.sensor==[] and f.coeff()==prior
  f.stage_table(2,(2000,45000));assert f.sensor==[] and f.coeff()==prior
  f.stage(2,1);rows.append(f.mark('inactive_profile_edits_do_not_apply_or_clear_current_carry',(40000,41000),[],prior))
  f.select(2);rows.append(f.mark('selected_index_before_deferred_apply_cache_still_initial_fixture',(1600,1600),[],prior))
  f.full_apply_prefix();rows.append(f.mark('ordinary_profile_apply_prefix_refreshes_selected_pair',(2000,45000),[(2000,40000)],(1,1,1,9,8,0,0)))
  # Known normal press/release callback boundaries from existing wheel/button
  # worker. This is direct helper replay, NOT injecting a new mapped input.
  f.sensor.clear();m.run(0xe068c98,45000,20000);rows.append(f.mark('known_temporary_DPI_override_helper',(45000,20000),[(40000,20000)],(1,9,8,1,1,0,0)))
  assert f.scale(1,-1)==(1,-1);assert f.coeff()[-2:]==(1,0)
  f.sensor.clear();assert m.run(0xe072a20,4)==1;rows.append(f.mark('mode4_rebind_prefix_no_DPI_apply_in_tested_stub',(45000,20000),[],(1,9,8,1,1,1,0)))
  # A complete ordinary mode4 initialization re-applies current effective pair;
  # the existing temporary override is not automatically cleared by this prefix.
  f.sensor.clear();assert m.run(0xe0728c4,4)==1;rows.append(f.mark('ordinary_mode4_init_reapplies_existing_override',(45000,20000),[(40000,20000)],(1,9,8,1,1,0,0)))
  f.sensor.clear();m.run(0xe068cb8);rows.append(f.mark('known_temporary_DPI_clear_restores_selected_profile',(2000,45000),[(2000,40000)],(1,1,1,9,8,0,0)))
  f.select(1);assert f.sensor==[];f.full_apply_prefix();rows.append(f.mark('ordinary_profile1_return_retains_its_selected_stage',(40000,41000),[(40000,40000)],(1,1,1,41,40,0,0)))
  # Native caller writes ordinary software coeffs before the lower callback and
  # does not consume its r0 return. Return 0 vs1 not assigned failure semantics.
  f.callback_ret=0;f.stage(1,2);rows.append(f.mark('ordinary_callback_return0_fixture_no_confirmation_of_physical_apply',(45000,50000),[(40000,40000)],(1,9,8,5,4,0,0)))
  return rows

def main():
 for n,h in PINS.items():assert sha((R/n).read_bytes())==h,n
 source=(R/'W135-LAB/FactoryProtocol.cs').read_text('utf-8-sig');assert 'Separate X/Y DPI' in source and '50000' in source
 im,stock=pinned();facts=scoped_static(im,stock);a=normal(stock);b=normal(im);assert a==b
 print(json.dumps(dict(no_device=True,no_physical_MMIO=True,no_firmware_output=True,plain_ordinary_scoped_only=True,source_pin_count=len(PINS),
  static=facts,ordinary_native_cases_per_image=len(a),native_equal_stock_W134=True,cases=a,
  legal_setting_fixture='Prior W135 ordinary DPI/table/stage/profile choices only; native same-mode apply uses ordinary descriptor callback stubs.',
  unknown=['Actual CPI accuracy, physical sensor applied timing/return semantics; ordinary optional scale preparation flag semantics.',
   'Other mode descriptor validity (mode2 cap static only); full resume callback/physical release not executed.',
   'Ordinary button physical source, exact debounce duration/profile field meaning and actual scheduling interleavings; static new boundary map only.']),indent=2))
if __name__=='__main__':main()
