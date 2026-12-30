"""Independent V2 metadata-only aggregation. No image loading, replay, device IO."""
from pathlib import Path
from collections import Counter,defaultdict
import hashlib,json
HERE=Path(__file__).resolve().parent
R=HERE.parent
PINS={
 'STOCK-FUNCTION-MAP-MASTER/master.json':'89c057ea8af99f1afd5f4436b6442dff631ae0cc12b75b5bf9540b3ad2928443',
 'STOCK-MOUSE-FUNCTION-DETAIL/evidence.json':'9bf0a9ebdc539e5cb7bd607830314abd318cb890920650e940f6b749a75e85f3',
 'STOCK-MOUSE-FUNCTION-DETAIL/verify.log':'6a5e2ae4d28baa0c7dbe94ef3422b7cd6df69ac11bdc4583b442d198932cd84d',
 'RECEIVER-LIFECYCLE-DETAIL/supplement.json':'84f88a9a30b5d0316475732249f665f9779a2e3e02980e574f558b829e61d141',
 'RECEIVER-LIFECYCLE-DETAIL/native-evidence.json':'9208691d124e761a039da63e284cae79db8a530aa5b4f2e563275ba151ebbc26',
 'STOCK-AUX-HID-DETAIL/evidence.json':'f21a149457c2f1885024153ff4cf1652305e63f475a723858b364ac8c04729a9',
 'STOCK-MOTION-QUALITY-DETAIL/evidence.json':'41b544a784a2c826412558e4a630760c35b060f525f2d40bc08fc543eb854707',
 'STOCK-MOTION-QUALITY-DETAIL/verify.log':'4586f0466ffbab8fd36fcf9a129c1daa1ed78897041064e12fd1609059207cb9',
}
MOUSE='mouse_cpurad';RECEIVER='receiver_cpurad';APP='receiver_cpuapp'
COPIES=((0x0e08a570,0x23001c58,0x4d88),(0x0e08f2f8,0x230069e0,0x2b98))
PRIORITY=('complete_trivial_return','bounded_entry_or_block','localized_entry_without_span','external_boundary')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads((R/p).read_text('utf-8-sig'))
def addr(a):return int(a,16)&~1
def check_manifest(name):
    p=R/name
    n=0
    for line in (p/'SHA256SUMS.txt').read_text('utf-8-sig').splitlines():
        h,f=line.split('  ',1)
        assert len(h)==64 and Path(f).name==f and f not in ('','.','..')
        assert sha(p/f)==h,(name,f)
        n+=1
    return dict(directory=name,count_verified=n,manifest_sha256=sha(p/'SHA256SUMS.txt'))
def intervals_merge(s):
    u=[]
    for a,b in sorted(s):
        assert a<b
        if u and a<=u[-1][1]:u[-1]=(u[-1][0],max(u[-1][1],b))
        else:u.append((a,b))
    return u
def size(s):return sum(b-a for a,b in intervals_merge(s))
def source_mouse(a,n):
    for s,d,m in COPIES:
        if d<=a<d+m:
            assert a+n<=d+m
            return s+a-d
    return a
def interval(a,n):
    s=source_mouse(a,n)
    assert 0x0e067000<=s<s+n<=0x0e091ea4
    return dict(begin=hex(s),end_exclusive=hex(s+n))
def conv(r):return (int(r['begin'],16),int(r['end_exclusive'],16))
def scope_flags(r,role):
    if role==MOUSE:
        g=r['grade'];f={'N':['native_replay'],'S':['static'],'B':['external_boundary']}[g]
        f+=['bounded_static_span']
        return g,sorted(f),'external_boundary' if g=='B' else 'bounded_entry_or_block'
    else:
        g=r['evidence'];m={'N':'native_replay','S':'static','B':'external_boundary'}
        return g,sorted(m[x]for x in g),'external_boundary' if 'B'in g else 'localized_entry_without_span'
def main():
    for p,h in PINS.items():assert sha(R/p)==h,p
    manifests=[check_manifest(n)for n in ('STOCK-FUNCTION-MAP-MASTER','RECEIVER-LIFECYCLE-DETAIL','STOCK-AUX-HID-DETAIL')]
    old=load('STOCK-FUNCTION-MAP-MASTER/master.json')
    mouse=load('STOCK-MOUSE-FUNCTION-DETAIL/evidence.json')
    rx=load('RECEIVER-LIFECYCLE-DETAIL/supplement.json')
    rn=load('RECEIVER-LIFECYCLE-DETAIL/native-evidence.json')
    aux=load('STOCK-AUX-HID-DETAIL/evidence.json')
    quality=load('STOCK-MOTION-QUALITY-DETAIL/evidence.json')
    roles={x['image_role']:x for x in old['image_overview']}
    assert rn['stock_sha256']==roles[RECEIVER]['stock_sha256']
    assert mouse['static']['independent_new_entries']==11 and mouse['static']['mid_function_anchors']==2
    assert mouse['native_equal_stock_W134'] and mouse['ordinary_native_cases_per_image']==14
    assert len(rx['functions'])==12 and len(rx['ordinary_static_anchors'])==5
    assert aux['ordinary_cases']==8 and aux['stock']==aux['W134']
    assert len(quality['static']['new_ordinary_entries'])==8 and quality['stock_W134_equal_in_tested_scope']
    by={(e['image_role'],e['stock_sha256'],addr(e['entry_address'])):e for e in old['catalogue']}
    assert len(by)==134
    anchors=[]
    increment=Counter()
    def add(role,a,rec,intervals):
        key=(role,roles[role]['stock_sha256'],a)
        if key in by:
            e=by[key];increment[(role,'duplicate')]+=1
            e['source_records'].append(rec)
            e['scopes_reported_by_sources']=sorted(set(e['scopes_reported_by_sources']+[rec['coverage_type']]),key=PRIORITY.index)
            e['scope_type']=e['scopes_reported_by_sources'][0]
            e['complete_function']=e['scope_type']=='complete_trivial_return'
            e['normalized_evidence']=sorted(set(e['normalized_evidence']+rec['normalized_evidence']))
            e['all_subsystem_labels']=sorted(set(e['all_subsystem_labels']+[rec['subsystem']]))
            e['selected_source_intervals']=[dict(begin=hex(x),end_exclusive=hex(y))for x,y in sorted(set(conv(s)for s in e['selected_source_intervals']+intervals))]
        else:
            increment[(role,'new')]+=1
            by[key]=dict(image_role=role,stock_sha256=key[1],entry_address=hex(a),
                 canonical_subsystem=rec['subsystem'],all_subsystem_labels=[rec['subsystem']],scope_type=rec['coverage_type'],
                 scopes_reported_by_sources=[rec['coverage_type']],normalized_evidence=rec['normalized_evidence'],
                 complete_function=False,source_records=[rec],selected_source_intervals=intervals)
    for i,row in enumerate(mouse['static']['entries']):
        a=addr(row['address']);n=row['comparison_span_not_function_length']
        assert row['stock_W134_equal']
        iv=interval(a,n)
        if not row['independent_entry']:
            anchors.append(dict(image_role=MOUSE,stock_sha256=roles[MOUSE]['stock_sha256'],address=hex(a),
                 kind='mid_function_code_anchor',label=row['name'],source_file='STOCK-MOUSE-FUNCTION-DETAIL/evidence.json',
                 grade=row['grade'],scope_note=row['unknown'],selected_source_intervals=[iv],count_as_function=False))
            continue
        g,flags,kind=scope_flags(row,MOUSE)
        group='button' if 'button' in row['name'] else 'settings'
        rec=dict(source_file='STOCK-MOUSE-FUNCTION-DETAIL/evidence.json',record_index=i,alias=row['name'],
                 original_evidence_grade=g,normalized_evidence=flags,subsystem=group,coverage_type=kind,
                 selected_span_bytes=n,evidence_reference='STOCK-MOUSE-FUNCTION-DETAIL/REPORT.md and evidence.json',
                 ordinary_inputs=row['inputs'],ordinary_outputs=row['outputs'],unverified=row['unknown'])
        add(MOUSE,a,rec,[iv])
    for i,row in enumerate(rx['functions']):
        a=addr(row['entry']);g,flags,kind=scope_flags(row,RECEIVER)
        rec=dict(source_file='RECEIVER-LIFECYCLE-DETAIL/supplement.json',record_index=i,alias=row['id'],
                 original_evidence_grade=g,normalized_evidence=flags,subsystem='lifecycle',coverage_type=kind,
                 selected_span_bytes=None,evidence_reference='RECEIVER-LIFECYCLE-DETAIL/README.md / native-evidence.json',
                 ordinary_inputs=row['input'],ordinary_outputs=row['output'],unverified=row['limit'])
        add(RECEIVER,a,rec,[])
    quality_upgrades=[];quality_new=0
    for i,row in enumerate(quality['static']['new_ordinary_entries']):
        a=addr(row['address']);n=row['checked_span_not_length'];assert row['stock_W134_same']
        key=(MOUSE,roles[MOUSE]['stock_sha256'],a)
        if key in by:
            assert a==0x0e06886c and by[key]['scope_type']=='external_boundary'
            quality_upgrades.append(hex(a))
        else:quality_new+=1
        g=row['grade'];flags=['bounded_static_span']+(['native_replay','new_bounded_arithmetic']if g=='N+' else ['static'])
        group='button' if 'button' in row['name'] else 'motion_quality'
        rec=dict(source_file='STOCK-MOTION-QUALITY-DETAIL/evidence.json',record_index=i,alias=row['name'],
            original_evidence_grade=g,normalized_evidence=flags,subsystem=group,coverage_type='bounded_entry_or_block',
            selected_span_bytes=n,evidence_reference='STOCK-MOTION-QUALITY-DETAIL/REPORT.md and evidence.json',
            ordinary_inputs=row['inputs'],ordinary_outputs=row['outputs'],
            unverified='ordinary arithmetic/storage/scoped code only; physical smoothing, actual settings and full latency not measured')
        add(MOUSE,a,rec,[interval(a,n)])
    assert quality_new==7 and len(quality_upgrades)==1
    for row in rx['ordinary_static_anchors']:
        a=addr(row['entry'])
        kind='ordinary_callback_literal_anchor' if 'literal' in row['role'] else 'ordinary_branch_or_callsite_anchor'
        anchors.append(dict(image_role=RECEIVER,stock_sha256=roles[RECEIVER]['stock_sha256'],address=hex(a),
             kind=kind,label=row['role'],source_file='RECEIVER-LIFECYCLE-DETAIL/supplement.json',grade='S',
             scope_note='not an independent function; no span length declared',selected_source_intervals=[],count_as_function=False))
    # AUX is a separate completed ordinary evidence review, not an independently enumerated function catalogue.
    # Link its bounded selected code spans to existing entry rows; retain unpromoted span anchors separately.
    aux_spans=[];aux_refs=[]
    for row in aux['ordinary_static']['verified_stock_W134_ordinary_submit_and_lock_spans']:
        a=addr(row['address']);n=row['size'];iv=interval(a,n);aux_spans.append(iv)
        key=(MOUSE,roles[MOUSE]['stock_sha256'],a)
        found=key in by
        detail=dict(source_file='STOCK-AUX-HID-DETAIL/evidence.json',address=hex(a),selected_span_bytes=n,
             selected_source_intervals=[iv],existing_entry=found,scope='new normal shared-controller/mutex and endpoint software enqueue evidence',
             evidence_flags=['bounded_static_span','native_replay'],no_independent_function_count=True)
        aux_refs.append(detail)
        if found:
            e=by[key];e.setdefault('supplementary_ordinary_evidence',[]).append(detail)
            # Keep base independent-directory span area separate from this supplemental evidence.
        else:
            anchors.append(dict(image_role=MOUSE,stock_sha256=key[1],address=hex(a),
                 kind='ordinary_lock_wrapper_bounded_anchor',label='known ordinary native mutex wrapper',
                 source_file='STOCK-AUX-HID-DETAIL/evidence.json',grade='bounded normal replay/span',
                 scope_note='known wrapper used in normal submit; no separate function catalogue in that report',
                 selected_source_intervals=[iv],count_as_function=False))
    pair=aux['ordinary_static']['known_ordinary_class_pair']
    assert pair[1]['name']=='auxiliary' and pair[1]['sof_callback_pointer']=='0x0'
    a=addr(pair[1]['known_ordinary_completion_pointer'])
    anchors.append(dict(image_role=MOUSE,stock_sha256=roles[MOUSE]['stock_sha256'],address=hex(a),
        kind='ordinary_auxiliary_completion_pointer_only',label='auxiliary ordinary HID IN-completion pointer',
        source_file='STOCK-AUX-HID-DETAIL/evidence.json',grade='static pointer only',
        scope_note='function body and physical completion not executed; no independent function count',
        selected_source_intervals=[],count_as_function=False))
    entries=sorted(by.values(),key=lambda e:(e['image_role'],addr(e['entry_address'])))
    assert len(entries)==164
    assert increment[MOUSE,'new']==18 and increment[RECEIVER,'new']==12 and increment[MOUSE,'duplicate']==1 and not increment[RECEIVER,'duplicate']
    assert len(anchors)==10
    for a in anchors:
        a['same_address_independent_catalogued']=(a['image_role'],a['stock_sha256'],addr(a['address']))in by
    # Separate independent-directory declared-span union and combined finite evidence union.
    overview=[]
    for role in (MOUSE,RECEIVER,APP):
        items=[e for e in entries if e['image_role']==role]
        owned=[conv(iv)for e in items for iv in e['selected_source_intervals']]
        explicit_anchors=[conv(iv)for a in anchors if a['image_role']==role for iv in a['selected_source_intervals']]
        supplemental=[conv(iv)for iv in aux_spans]if role==MOUSE else[]
        stats=[]
        for group in sorted({e['canonical_subsystem']for e in items}):
            subset=[e for e in items if e['canonical_subsystem']==group]
            ss=[conv(iv)for e in subset for iv in e['selected_source_intervals']]
            stats.append(dict(subsystem=group,unique_entry_addresses=len(subset),
                  scope_type_counts=dict(Counter(e['scope_type']for e in subset)),
                  evidence_flag_counts=dict(Counter(f for e in subset for f in e['normalized_evidence'])),
                  independent_catalogue_span_union_bytes=size(ss)if ss else None))
        overview.append(dict(image_role=role,stock_sha256=roles[role]['stock_sha256'],
            known_original_defined_record_bytes=roles[role]['known_original_defined_record_bytes'],
            unique_entry_addresses=len(items),scope_type_counts=dict(Counter(e['scope_type']for e in items)),
            complete_trivial_return_count=sum(e['complete_function']for e in items),complete_nontrivial_functions_proven=0,
            evidence_flag_counts=dict(Counter(f for e in items for f in e['normalized_evidence'])),
            independent_catalogue_span_union_bytes=size(owned)if owned else None,
            including_declared_anchor_and_auxiliary_spans_union_bytes=size(owned+explicit_anchors+supplemental)if owned or explicit_anchors or supplemental else None,
            declared_nonentry_anchors=sum(a['image_role']==role for a in anchors),
            span_note='Existing declared bounded source-byte spans only; not reconstructed function body or whole-image coverage.',
            subsystem_stats=stats))
    gaps=json.loads((HERE/'gaps.json').read_text('utf-8-sig'))
    for g in gaps:
        for p in g['local_evidence']:assert (R/p).is_file(),p
    return_value=dict(schema_version=2,base_snapshot='STOCK-FUNCTION-MAP-MASTER/master.json',
            source_pins=PINS,prior_manifest_integrity=manifests,
            included_after_completion='STOCK-MOTION-QUALITY-DETAIL (completed and pinned before V2 publication)',
            source_rows_independent_catalogues=180,unique_entry_addresses=164,
            duplicate_base_mouse_address_count=15,upgraded_existing_motion_boundary_count=1,new_independent_mouse_entries=18,new_independent_receiver_entries=12,
            anchors_not_independent_count=10,complete_trivial_functions=1,complete_nontrivial_functions_proven=0,
            whole_firmware_function_count=None,whole_firmware_decompilation_percentage=None,
            image_overview=overview,coverage_type_definition=old['coverage_type_definition'],
            unknown_images=old['unknown_images'],gaps=gaps,
            separate_completed_evidence=dict(
              auxiliary_ordinary_USB=dict(source='STOCK-AUX-HID-DETAIL/evidence.json',normal_cases=8,matched_existing_entry_count=sum(x['existing_entry']for x in aux_refs),
                  unpromoted_span_anchor_count=sum(not x['existing_entry']for x in aux_refs),
                  callback_pointer_anchor_count=1,body_unknown=True,auxiliary_sof_callback_absent=True,
                  ordinary_contention_possible_not_measured=True,shared_mutex_and_two_endpoint_queue_proven_in_fixture=True,refs=aux_refs),
              mouse_detail=dict(source='STOCK-MOUSE-FUNCTION-DETAIL/evidence.json',normal_cases_per_image=14,
                  direct_branch_anchors_verified=mouse['static']['ordinary_direct_branch_anchors_verified'],
                  ordinary_callback_pointer_pairs=mouse['static']['ordinary_callback_pointer_pairs'],
                  mid_function_anchors=2,not_counted_as_extra_functions=True),
              motion_quality=dict(source='STOCK-MOTION-QUALITY-DETAIL/evidence.json',new_independent_entries=7,existing_boundary_upgraded=quality_upgrades,
                    ordinary_gain_and_delay_storage_evidence=True,physical_sensor_smoothing_unknown=True,current_optional_mode_unverified=True,
                    not_a_hardware_sensorlock_claim=True),
              receiver_life=dict(source='RECEIVER-LIFECYCLE-DETAIL/native-evidence.json',primary_case_records=len(rn['cases']),additional_no_ready_control_present=('no_ready_control'in rn),additional_late_completion_control_present=('delayed_completion'in rn),
                  ordinary_registered_callback_executed=True,physical_wake_and_cancel_unknown=True,
                  static_nonentry_anchors=5,not_counted_as_extra_functions=True)),
            catalogue=entries,nonentry_anchors=anchors,no_firmware_read=True,no_device_io=True,no_firmware_output=True)
    print(json.dumps(return_value,indent=2,ensure_ascii=True))
if __name__=='__main__':main()
