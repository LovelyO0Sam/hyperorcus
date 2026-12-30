"""Static ordinary mode namespace/boundary audit only.
Current ORCUS mode4 prior evidence verified; NO alternate modes initialized,
no virtual data injection, guessed values, downstream hardware or services.
No device, firmware output, unknown resource or protected analysis.
"""
from pathlib import Path
import sys,hashlib,json
HERE=Path(__file__).resolve().parent;R=HERE.parent;ROOT=R.parent
sys.path.insert(0,str(R/'W145-LAB'))
from audit import pinned,CONF,DESC,REPORT_DIV,REPORT_COUNT
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
PINS={
 'research/W140-LAB/FactoryProtocol.cs':'d712f909577bca11f920089c4845d1931a9cfe0cebe46f438d9d0713b0b85298',
 'research/W140-LAB/FactoryTests.cs':'1b7a62d4b7b8390b1e8cadbed4f5e74ca190d4e398a6b07d843fe7755d3e7ef8',
 'control-studio-v3/NativeCheck.cs':'e42a355a01c408ddcbb8fdb0e10a5fdcf9d883502fe403971d5f96784933d7ae',
 'research/W145-LAB/audit.py':'32f4c7486e81ab2dd1bb6c3297c1f2822edc5e032c8e4d1a2bd70fe8b095c0d5',
 'research/W145-LAB/evidence.json':'16e8b40d0cfcd257505ae2fbd6303631d344ece3a65d85f0ac7abd37d0ce9e87',
 'research/W134-LAB/installed.log':'8b9686419daff64ccfb1b957abdfbc20d76dc3b6ea1ca5841553834ff72ff5a7',
 'research/STOCK-MOUSE-FUNCTION-DETAIL/REPORT.md':'5c58775a260104093d729d0891fa7dee3f6fdb77ba9e1487c3c4fa5d0ab879b1',
 'research/STOCK-MOUSE-FUNCTION-DETAIL/verify_detail.py':'2fe6625fd0eda39dd26e4bbabf54500ad022a4270d643475b6903e41e6c3a314',
 'research/STOCK-LOD-SETTINGS-DETAIL/evidence.json':'2a5b80b7b28db1a20a87a2273b3d0f066f40e7c28e425d81d881182a25ad0ce6',
 'research/W159-LAB/evidence.json':'06d56be5017ec93b626754ddcf7f65ed5a1ac2c2b173d40ab63f1e45bc4a0de4',
}
# Only already-identified normal ordinary software entry/anchor prefixes.
SPANS=(('ordinary_mode_initializer_selection_prefix',0xe0728c4,0xe0728f0),('ordinary_rebind_selection_prefix',0xe072a20,0xe072a4c),('ordinary_report_selector_descriptor_gate',0xe072a7c,0xe072ab0),('ordinary_axis_coefficient_cap_selection',0xe0730bc,0xe0730da),('ordinary_sensor_model_GET_route',0xe07181c,0xe07182e))
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 for p,want in PINS.items():assert sha((ROOT/p).read_bytes())==want,p
 old=json.loads((ROOT/'research/W145-LAB/evidence.json').read_text('utf-8-sig'));assert old['static']['saved_w134_readback_sensor_mode']==4
 assert old['static']['mode4_descriptor_launch_slot_points_to_native_spi_callback']and old['static']['mode4_descriptor_completion_slot_points_to_native_motion_producer']
 form=(ROOT/'research/W140-LAB/FactoryProtocol.cs').read_text('utf-8-sig');mock=(ROOT/'control-studio-v3/NativeCheck.cs').read_text('utf-8-sig')
 assert 'Rates={500,1000,2000,4000,8000}'in form and 'RateCodes={2,1,32,64,128}'in form and 'before.Sensor==4'in form
 assert 'if(c==0)ok=n==2&&Profile(p)&&RateCodes.Contains(q[8])'in form
 assert 'm.Sensor=2;var other=o.ReadNative();Refuse'in mock  # explicitly mock negative control, not hardware mode2 evidence
 log=(ROOT/'research/W134-LAB/installed.log').read_text('utf-8-sig');assert 'W134 / 0x0134 profile 1 rate 8000 stage 1 X 3200 Y 3200 sensor 4' in log
 im,st=pinned();d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);out=[]
 for name,a,b in SPANS:
  raw=st.get(a,b-a);assert raw==im.get(a,b-a) and len(raw)==b-a
  out.append(dict(name=name,start=hex(a),end_exclusive=hex(b),comparison_span_not_full_function_length=b-a,sha256=sha(raw),stock_W134_equal=True))
 def inst(a):
  i=next(d.disasm(st.get(a,4),a,1));return i.mnemonic,i.op_str
 for a,op,operand in ((0xe0728ca,'cmp','r0, #1'),(0xe0728d6,'ldr','r3, [pc, #0xc4]'),(0xe0728d8,'strb','r5, [r3]'),(0xe0728da,'movs','r0, #1'),(0xe0728de,'cmp','r0, #2'),(0xe0728e0,'beq','#0xe0728d6'),(0xe0728e2,'cmp','r0, #4'),(0xe0728e4,'bne','#0xe0728da'),(0xe0728ee,'str','r3, [r4, #4]'),(0xe072a26,'cmp','r0, #4'),(0xe072a30,'bne','#0xe072a48'),(0xe072aa0,'cbz','r3, #0xe072ab0'),(0xe072aa2,'ldr.w','r3, [r3, #0x43]'),(0xe072aa6,'cbz','r3, #0xe072ab0'),(0xe072aae,'bx','r3'),(0xe0730c0,'movw','r5, #0x7530'),(0xe0730c6,'movw','r4, #0x9c40'),(0xe0730ca,'cmp','r6, #2'),(0xe07181e,'ldrb','r3, [r3]')):assert inst(a)==(op,operand),(hex(a),inst(a))
 assert st.u32(0xe072994)==REPORT_DIV and st.u32(0xe072998)==REPORT_COUNT
 tag=st.u32(0xe07299c);assert tag==st.u32(0xe073188) and tag!=CONF
 assert st.u32(0xe0729a0)==CONF and st.u32(0xe0729a4)==DESC and st.u32(0xe071898)==st.u32(0xe072c40)==CONF
 # Only direct already-known ordinary mode init/rebind anchors from W145.
 # Their argument provenance is unproved; do not chase previous unknown
 # source/condition or search broad code. No mode parameter was supplied.
 args=((0xe06d3de,0xe06d3e0,'r4',0xe0728c4),(0xe06e8b4,0xe06e8b6,'r5',0xe0728c4),(0xe06d446,0xe06d448,'r4',0xe072a20),(0xe06e8d0,0xe06e8d2,'r5',0xe072a20))
 for load,call,reg,target in args:
  assert inst(load)==('mov',f'r0, {reg}')and inst(call)==('bl',f'#{target:#x}')
 print(json.dumps(dict(no_device=True,no_MMIO=True,no_firmware_output=True,static_only=True,alternate_mode_execution_count=0,native_mode4_not_rerun=True,source_pin_count=len(PINS),scoped_spans=out,ordinary_previous_call_anchors_verified=4,mode_argument_source_not_established=True,
 hardware_evidence=dict(prior_W134_installed_readback_sensor=4,prior_W134_configured_rate_Hz=8000,current_live_device_not_read=True,other_mode_hardware_evidence_present_in_reviewed_scope=False),
 namespace_facts=dict(internal_cap_tag_differs_from_reported_sensor_runtime_byte=True,model_GET_and_report_selector_use_same_runtime_state=True,internal_tag_controls_known_30000_cap_if_equal_2=True,otherwise_static_cap40000=True,initializer_mode1_2_branch_only_writes_internal_tag_after_shared_counter_reset=True,initializer_non1_2_4_returns_without_tag_or_descriptor_assignment_in_prefix=True,rebind_only_mode4_assigns_known_descriptor=True,report_selector_uses_runtime_descriptor_callback_not_internal_tag=True,missing_descriptor_negative_control_not_legal_mode_path=True),
 legal_UI_scope=dict(verified_rates=[500,1000,2000,4000,8000],legacy_decode_only_rate_codes_not_new_mode_transport_support=True,mode_switch_not_proven_as_supported_user_setting=True,old_sensor2_fixture_is_negative_mock_control=True),
 conclusion='No supported ordinary mode1/2/3 input source or legitimate data path proved for this physical ORCUS in reviewed artifacts. Stop alternate-mode path; no new firmware, mode writes, test inputs or hardware claims.')))
if __name__=='__main__':main()
