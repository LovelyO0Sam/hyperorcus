"""Scoped normal auxiliary IN completion provenance. No device access or native execution.
One known registered callback veneer and direct target prefix only. Stop before unknown state branch."""
from pathlib import Path
import hashlib,json,sys
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
R=ROOT/'research'
PINS={
'research/STOCK-AUX-HID-DETAIL/evidence.json':'f21a149457c2f1885024153ff4cf1652305e63f475a723858b364ac8c04729a9',
'research/STOCK-FUNCTION-MAP-USB/evidence.json':'543da03b9d16d56c0932bdfe4e8858bd8e97f4e1982e3ed1e72cb4d12188774f',
'research/STOCK-FUNCTION-MAP-USB/audit.py':'4d988c0a18163644fdd9511533bf752a08d429a3934bf3b95d0102a7f34ca1e2',
'research/STOCK-FUNCTION-MAP-USB/REPORT.md':'defb64ec1147dd11d6947e239751d90134913abc8334a0a6af52f3fb24e84dd4',
'research/STOCK-FUNCTION-MAP-MASTER-V3/master.json':'7e26ae81ea128114f481f6cf315a87e4adbf26dfe0a44af984a380dfe14e121f',
'research/W139-LAB/native-results.json':'f350f43f88c8e127d0c61f7fc19fcb99d0ddd39a9dce184ace9839e6490c557e',
'research/W139-LAB/REPORT.md':'ff3314df269d130205f75ab9c9e6e997faca5b7227093e3493a1218b26a08c46',
'research/W140-LAB/README.md':'874c95cae6a82b29eb0a2c94d51054968426406a689e1f8ccb1443be7e075f15',
'control-studio-v3/NativePage.cs':'ccada57b0c8e3e778adf77b3671a59ed73b7bc9d2b283d9127d4da1613297b11'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def metadata(p):return json.loads((ROOT/p).read_text('utf-8-sig'))
def digest(b):return hashlib.sha256(b).hexdigest()
def main():
    for p,h in PINS.items():assert sha(ROOT/p)==h,p
    sys.path.insert(0,str(R/'STOCK-FUNCTION-MAP-USB'))
    import audit as u
    old=metadata('research/STOCK-AUX-HID-DETAIL/evidence.json')
    ub=metadata('research/STOCK-FUNCTION-MAP-USB/evidence.json')
    pri=metadata('research/W139-LAB/native-results.json')
    v3=metadata('research/STOCK-FUNCTION-MAP-MASTER-V3/master.json')
    pair=old['ordinary_static']['known_ordinary_class_pair']
    assert old['ordinary_cases']==8 and old['stock']==old['W134']
    assert pair[1]['name']=='auxiliary' and pair[1]['known_ordinary_completion_pointer']=='0xe08059b'
    assert pair[1]['sof_callback_pointer']=='0x0' and pair[0]['class_api']==pair[1]['class_api']
    # Identity only: use only the already scoped ordinary images and public standard class pointer.
    p=u.IMAGES['mouse'].path;w=R/'W134-LAB/W134-OFFLINE.hex'
    assert u.sha(p)==u.IMAGES['mouse'].sha256==ub['stock_sha256']
    assert u.sha(w)==u.EXPECTED_W134==ub['W134_sha256']
    si,wi=u.Image(p),u.Image(w);ds=Cs(CS_ARCH_ARM,CS_MODE_THUMB)
    observations=[]
    for im in (si,wi):
        ptr=u.u32(im,0xe089730+0x18)
        assert ptr==0xe08059b
        a=ptr&~1
        veneer=u.rd(im,a,4)
        ins=list(ds.disasm(veneer,a))
        assert len(ins)==1 and ins[0].mnemonic=='b.w' and ins[0].size==4
        target=int(ins[0].op_str.removeprefix('#'),0)
        assert target==0xe06e034  # Known direct tail-call only.
        prefix=u.rd(im,target,14)
        decoded=list(ds.disasm(prefix,target))
        assert [i.mnemonic for i in decoded]==['push','sub','ldr','lda','cmp','bne']
        # No interpretation of the state literal, no lookup of the branch target,
        # no vendor/other-class paths, no execution of callback or incoming reports.
        observations.append(dict(registered_IN_completion_pointer=hex(ptr),ordinary_entry=hex(a),
          direct_tail_target=hex(target),veneer_span_bytes=4,veneer_sha256=digest(veneer),
          target_scoped_prefix_bytes=14,target_prefix_sha256=digest(prefix),
          first_branch_reached_in_static_prefix=True,unknown_state_gate_followed=False))
    assert observations[0]==observations[1]
    prior_anchor=[x for x in v3['nonentry_anchors']if x['image_role']=='mouse_cpurad'and x['address']=='0xe08059a']
    assert len(prior_anchor)==1 and prior_anchor[0]['kind']=='ordinary_auxiliary_completion_pointer_only'
    assert not any(x['image_role']=='mouse_cpurad' and int(x['entry_address'],16) in (0xe08059a,0xe06e034) for x in v3['catalogue'])
    pmap={x['name']:x['priority'] for x in pri['native_priorities']}
    assert pmap=={'wheel/button event':2,'macro':6,'motion':6}
    assert len(pri['button_dispatch'])==20
    assert all(1<=x['key']<=5 for x in pri['button_dispatch'])
    ui=(ROOT/'control-studio-v3/NativePage.cs').read_text('utf-8-sig').splitlines()
    # Only the existing public UI reset warning is used, not any payload or command protocol.
    assert '按钮映射' in ui[199] and '原厂会重置' in ui[199]
    # Named source records establish button mapping as a reset category, not an independently validated
    # legal standard-keyboard/media setter. No attempt to guess action codes from unknown branches.
    rows=[
      dict(address='0xe08059a',name='ordinary_aux_IN_completion_veneer',grade='S',
           span_not_function_length=4,evidence='registered ordinary auxiliary class pointer and direct tail branch equal in two images',
           status='prior V3 pointer anchor can be promoted to known ordinary callback entry',
           prior_nonentry_anchor=True,not_complete_app_callback=True),
      dict(address='0xe06e034',name='ordinary_aux_IN_completion_direct_target_boundary',grade='B',
           span_not_function_length=14,evidence='known direct registered callback target; first unknown state gate only',
           status='boundary not an independently verified producer or analyzed full function',
           independent_producer_entry=False,not_complete_app_callback=True)]
    print(json.dumps(dict(scope='normal standard auxiliary class pointer/provenance plus existing ordinary evidence; no protected/unknown path followed',
      source_pins=PINS,stock_sha256=ub['stock_sha256'],W134_sha256=ub['W134_sha256'],
      static_comparison_identical=True,static_evidence=observations[0],catalogue_supplement=rows,
      existing_native_evidence=dict(source='STOCK-AUX-HID-DETAIL/evidence.json',old_normal_cases=old['ordinary_cases'],
          same_generic_class_api=True,shared_controller_mutex_normal_user_path=True,
          two_software_endpoint_queues_coexist_in_fixture=True,additional_native_replay_cases=0),
      existing_thread_evidence=dict(source='W139-LAB/native-results.json',normal_priorities=pmap,
          checked_ordinary_button_transitions=20,only_mouse_buttons_1_to_5_in_observed_dispatches=True,
          standard_auxiliary_producer_link_confirmed=False,do_not_infer_macro_or_button_priority_for_aux=True),
      normal_user_mapping_evidence=dict(source='control-studio-v3/NativePage.cs:200',button_mapping_in_reset_warning=True,
          independently_supported_ordinary_media_keyboard_binding_path_proven=False,
          ordinary_settings_sources=['STOCK-FUNCTION-MAP-USB/REPORT.md','W140-LAB/README.md']),
      confirmed_standard_auxiliary_producer_entry_count=0,ordinary_producer_priority_known=False,
      ordinary_producer_wake_from_completion_proven=False,ordinary_auxiliary_SOF_user_callback_present=False,
      boundary='Stop before unknown state gate and before mixed vendor report producer; no unknown action-code inference, no additional natural report fixtures',
      device_access=False,physical_latency_measured=False,firmware_generated=False),ensure_ascii=True,indent=2))
if __name__=='__main__':main()

