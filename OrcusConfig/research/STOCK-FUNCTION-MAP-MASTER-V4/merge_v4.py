"""Strict V4 snapshot: prior ordinary research metadata only.
No image load, native replay, unknown scan, or device operations."""
from pathlib import Path
from collections import Counter
from copy import deepcopy
import hashlib,json
HERE=Path(__file__).resolve().parent; R=HERE.parent
MOUSE='mouse_cpurad';RX='receiver_cpurad';APP='receiver_cpuapp'
COPIES=((0x0e08a570,0x23001c58,0x4d88),(0x0e08f2f8,0x230069e0,0x2b98))
PRIORITY=('complete_trivial_return','bounded_entry_or_block','localized_entry_without_span','external_boundary')
PINS={
'STOCK-FUNCTION-MAP-MASTER-V3/master.json':'7e26ae81ea128114f481f6cf315a87e4adbf26dfe0a44af984a380dfe14e121f',
'STOCK-FUNCTION-MAP-MASTER-V3/gaps.json':'be3cbebe9e9df29a5149db7c16509df739c570574700253ba9a0ab4107e46f6f',
'STOCK-WHEEL-IDLE-DETAIL/evidence.json':'6c7be6126201ce37dd3414493e819d2476e18f83658698622599dd1797fd0221',
'STOCK-WHEEL-IDLE-DETAIL/REPORT.md':'04c0a3a490fe95e24c3448c22544a1d3e90b2cb7203a879e06bc1c1d7ec139d9',
'STOCK-WHEEL-IDLE-DETAIL/verify.log':'6a2fd4218e09a6deba752854ee0129850e337e824251ca76244847807f164059',
'STOCK-AUX-PRODUCER-DETAIL/evidence.json':'5068380eceaafd10af674b5e27612d63bb26a5f8e46105d7dacd3483e76a759c',
'STOCK-AUX-PRODUCER-DETAIL/README.md':'6cb580af4655cba587e43af07b80e1a9d87f00c9f91b8161fc127547b5b913ab',
'STOCK-SAMPLE-IDENTITY-DETAIL/evidence.json':'4be13ab4e28c48b4da27d6868165a8a792b53c65b00d137b1abc13d6b52185fd',
'STOCK-SAMPLE-IDENTITY-DETAIL/REPORT.md':'f4a9a399c3e9aba52ec0c77ddd13ee54ff24f3a4559b3dc507f937f1421fa305',
'STOCK-IDLE-LIFECYCLE-DETAIL/evidence.json':'f23b017c8d20999db9c69198dd5d8859522d5fd9bf0f85a84f33351f7ac36546',
'STOCK-IDLE-LIFECYCLE-DETAIL/REPORT.md':'d53564c87cde9ca12a64b27fc819ab352d41e466197fa0c3a9364daef54a350d',
'STOCK-IDLE-LIFECYCLE-DETAIL/verify.log':'6e12c9919a5992be058437ebac8679394f8056178619eaed04bac578e3f4dfb6',
'STOCK-LOD-SETTINGS-DETAIL/evidence.json':'2a5b80b7b28db1a20a87a2273b3d0f066f40e7c28e425d81d881182a25ad0ce6',
'STOCK-LOD-SETTINGS-DETAIL/REPORT.md':'c8a93fa66324d8124628a9c027729468053cd0a6b78452f612dba4fc1f891952',
'STOCK-LOD-SETTINGS-DETAIL/verify.log':'228538f63ea6bdf67eca77d372e4c4e59ef5b508c7acd0c283f38752cb164803',
'STOCK-BATTERY-STATUS-DETAIL/evidence.json':'519f24ede69bc12d0caf6190dcd6751d752af6c41344a2ca419adf00f08a3a46',
'STOCK-BATTERY-STATUS-DETAIL/REPORT.md':'44405ee56e82e2ff98b5dad9e923e7bcc5c36eb0a59df5333e8c05604ef6ccc4',
'STOCK-BATTERY-STATUS-DETAIL/verify.log':'1276a04182a21789989f771083b0a5f3517bbb9d925f8b3c32bbdd92b74aba2c',
'WHEEL-IDLE-OWNER-REFERENCE/evidence.json':'a87beb8a9784243cf31e5b88073fc46fb93b62fe5e0baa730ab7aaa0729a7a63',
'WHEEL-IDLE-OWNER-REFERENCE/REPORT.md':'ae4312d63b5e8a9fad22df53b2ad17e0b5658fe660dff7742c5e9edf61208523',
'WHEEL-IDLE-OWNER-REFERENCE/verify.log':'d5a8fb9a190c41d07d1c1481cc6dee95f55def9acbfda0cbae2c7a552c0e3664'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads((R/p).read_text('utf-8-sig'))
def manifest(d):
    p=R/d
    n=0
    for line in (p/'SHA256SUMS.txt').read_text('utf-8-sig').splitlines():
        h,f=line.split('  ',1)
        assert len(h)==64 and Path(f).name==f and f not in ('','.','..')
        assert sha(p/f)==h,(d,f)
        n+=1
    return dict(directory=d,count_verified=n,manifest_sha256=sha(p/'SHA256SUMS.txt'))
def addr(a):return int(a,16)&~1
def conv(r):return int(r['begin'],16),int(r['end_exclusive'],16)
def interval(a,n):
    for s,d,m in COPIES:
        if d<=a<d+m:
            assert a+n<=d+m
            a=s+a-d
            break
    assert 0x0e067000<=a<a+n<=0x0e091ea4
    return dict(begin=hex(a),end_exclusive=hex(a+n))
def merged(ss):
    result=[]
    for a,b in sorted(set(ss)):
        assert a<b
        if result and a<=result[-1][1]:
            result[-1]=(result[-1][0],max(b,result[-1][1]))
        else:result.append((a,b))
    return result
def area(ss):return sum(b-a for a,b in merged(ss))
def unique_intervals(xs):
    return [dict(begin=hex(a),end_exclusive=hex(b)) for a,b in sorted(set(conv(x)for x in xs))]
def flags(g,span=True):
    out=[]
    if span:out+=['bounded_static_span']
    if 'N' in g:out+=['native_replay']
    if 'S' in g:out+=['static']
    if 'B' in g:out+=['external_boundary']
    return sorted(out)
def main():
    for p,h in PINS.items():assert sha(R/p)==h,p
    manifests=[manifest(d)for d in ('STOCK-FUNCTION-MAP-MASTER-V3','STOCK-AUX-PRODUCER-DETAIL','STOCK-SAMPLE-IDENTITY-DETAIL')]
    old=load('STOCK-FUNCTION-MAP-MASTER-V3/master.json')
    roles={r['image_role']:r for r in old['image_overview']}
    by={(e['image_role'],e['stock_sha256'],addr(e['entry_address'])):deepcopy(e)for e in old['catalogue']}
    anchor_by={(a['image_role'],a['stock_sha256'],int(a['address'],16)):deepcopy(a)for a in old['nonentry_anchors']}
    assert len(by)==204 and len(anchor_by)==19
    count={};upgrades=[];promoted=[]
    def key(role,a):return role,roles[role]['stock_sha256'],a
    def tally(d,k):count.setdefault(d,Counter())[k]+=1
    def entry(a,source,i,name,grade,n,group,meaning,kind=None,promote=False):
        k=key(MOUSE,a);d=source.split('/')[0];fs=flags(grade)
        kind=kind or ('external_boundary'if grade=='B'else 'bounded_entry_or_block')
        iv=[interval(a,n)]
        rec=dict(source_file=source,record_index=i,alias=name,original_evidence_grade=grade,normalized_evidence=fs,
            subsystem=group,coverage_type=kind,selected_span_bytes=n,evidence_reference=d+'/evidence.json / report',
            ordinary_outputs=meaning,unverified='Limited ordinary source span/normal fixture or explicit boundary only; actual physical timing and complete implementation unknown.')
        if k in by:
            e=by[k];oldscope=e['scope_type'];oldflags=set(e['normalized_evidence'])
            e['source_records'].append(rec)
            e['scopes_reported_by_sources']=sorted(set(e['scopes_reported_by_sources']+[kind]),key=PRIORITY.index)
            e['scope_type']=e['scopes_reported_by_sources'][0]
            e['all_subsystem_labels']=sorted(set(e['all_subsystem_labels']+[group]))
            e['normalized_evidence']=sorted(oldflags|set(fs))
            e['selected_source_intervals']=unique_intervals(e['selected_source_intervals']+iv)
            tally(d,'existing_entry_refs')
            if oldscope!=e['scope_type'] or oldflags!=set(e['normalized_evidence']):
                upgrades.append(dict(address=hex(a),image_role=MOUSE,source=source,prior_scope=oldscope,new_scope=e['scope_type'],
                  added_flags=sorted(set(e['normalized_evidence'])-oldflags)))
        else:
            e=dict(image_role=MOUSE,stock_sha256=k[1],entry_address=hex(a),canonical_subsystem=group,
                all_subsystem_labels=[group],scope_type=kind,scopes_reported_by_sources=[kind],
                normalized_evidence=fs,complete_function=False,source_records=[rec],selected_source_intervals=iv)
            by[k]=e;tally(d,'new_entry_addresses')
        if promote:
            p=anchor_by.pop(k)
            assert p['kind']=='ordinary_auxiliary_completion_pointer_only'
            e['prior_nonentry_anchor']=p
            promoted.append(dict(image_role=MOUSE,address=hex(a),prior_anchor=p,new_entry_source=source,
                no_double_count_as_active_anchor=True))
            tally(d,'promoted_prior_pointer_anchor')
    def anchor(a,source,i,name,grade,n,kind,note):
        k=key(MOUSE,a);d=source.split('/')[0]
        assert k not in by,('anchor is already an entry',hex(a),source)
        iv=[interval(a,n)]if n else []
        rec=dict(source_file=source,record_index=i,label=name,grade=grade,selected_span_bytes=n,
            selected_source_intervals=iv,scope_note=note,no_independent_entry_count=True)
        if k in anchor_by:
            p=anchor_by[k];p.setdefault('supplementary_ordinary_evidence',[]).append(rec)
            p['selected_source_intervals']=unique_intervals(p['selected_source_intervals']+iv)
            tally(d,'existing_anchor_refs')
        else:
            anchor_by[k]=dict(image_role=MOUSE,stock_sha256=k[1],address=hex(a),kind=kind,label=name,
                source_file=source,grade=grade,scope_note=note,selected_source_intervals=iv,count_as_function=False,
                source_records=[rec])
            tally(d,'new_anchor_addresses')
    # Wheel-idle: five documented existing callable entries; six non-entry comparison ranges.
    d='STOCK-WHEEL-IDLE-DETAIL';source=d+'/evidence.json';s=load(source)
    assert s['stock_W134_identical'] and not s['real_sensor_freeze_or_callback_delivery_proven']
    rows=s['static']['entries'];assert len(rows)==11
    known={0xe072a7c,0xe07efbc,0xe0692dc,0xe080596,0xe072a20}
    for i,r in enumerate(rows):
        a=addr(r['address']);n=r['comparison_span_not_function_length'];g=r['grade'];name=r['name']
        if a in known:
            assert key(MOUSE,a) in by
            entry(a,source,i,name,g,n,by[key(MOUSE,a)]['canonical_subsystem'],r['meaning'])
        else:anchor(a,source,i,name,g,n,'ordinary_branch_or_callsite_anchor',r['meaning']+'; not a callable entry')
    count[d]['input_metadata_rows']=len(rows)
    # AUX: prior static callback pointer now has a genuine ordinary registered veneer.
    # Directly called target is only a known external callback boundary; no producer/function body claim.
    d='STOCK-AUX-PRODUCER-DETAIL';source=d+'/evidence.json';s=load(source)
    assert s['stock_sha256']==roles[MOUSE]['stock_sha256'] and s['static_comparison_identical']
    assert s['confirmed_standard_auxiliary_producer_entry_count']==0 and not s['ordinary_producer_priority_known']
    rows=s['catalogue_supplement'];assert len(rows)==2
    for i,r in enumerate(rows):
        a=addr(r['address']);promote=r.get('prior_nonentry_anchor',False)
        assert a in (0xe08059a,0xe06e034)
        entry(a,source,i,r['name'],r['grade'],r['span_not_function_length'],'usb',r['evidence']+'; '+r['status'],promote=promote)
    count[d]['input_metadata_rows']=len(rows)
    # Sample identity: existing ordinary entry proof and RAM data anchors. Never convert data
    # address or counter width into a firmware function or a selected source-code range.
    d='STOCK-SAMPLE-IDENTITY-DETAIL';source=d+'/evidence.json';s=load(source)
    assert s['stock_W134_retry_results_identical'] and s['ordinary_retry_cases_per_image']==8
    assert not s['unique_acquisition_id_known_in_ordinary_callback_data']
    rows=s['static']['compared_existing_entries'];datas=s['static']['ordinary_data_anchors']
    assert len(rows)==2 and len(datas)==3 and s['static']['new_independent_function_entries']==0
    for i,r in enumerate(rows):
        a=addr(r['address']);assert key(MOUSE,a) in by
        entry(a,source,i,r['name'],r['grade'],r['compared_span_not_function_length'],'motion',r['name'])
    for i,r in enumerate(datas):
        anchor(int(r['address'],16),source,i,r['role'],'N+',None,'ordinary_RAM_data_anchor',r['role']+'; no ROM code span or function')
    count[d]['input_metadata_rows']=len(rows)+len(datas)
    # Idle lifecycle: independent normal callable entries (actual known helper/ordinary request
    # entry or normal software prefix), distinct from setter internal routes and callsite anchors.
    # The alternate 1-unit static-only prefix lacks a confirmed independent caller/entry;
    # conservatively retain as anchor rather than count.
    d='STOCK-IDLE-LIFECYCLE-DETAIL';source=d+'/evidence.json';s=load(source)
    assert s['stock_W134_identical'] and not s['actual_normal_motion_or_button_physical_wake_source_proven']
    rows=s['static']['entries'];assert len(rows)==18
    independent={0xe06ffc8,0xe06d4b4,0xe06d4c4,0xe06d1a0,0xe06d678,0xe06d6d4,0xe06d4a8,0xe06d28c,0xe07e0bc,0xe07de80}
    for i,r in enumerate(rows):
        a=addr(r['address']);n=r['comparison_span_not_function_length'];g=r['grade'];name=r['name']
        if a in independent:
            entry(a,source,i,name,g,n,'lifecycle',r['meaning'])
        else:
            kind='ordinary_unconfirmed_entry_prefix_anchor'if a==0xe06d6f8 else 'ordinary_branch_or_callsite_anchor'
            anchor(a,source,i,name,g,n,kind,r['meaning']+'; no independently established callable entry counted')
    count[d]['input_metadata_rows']=len(rows)
    # LOD and battery contain internal ordinary routes, extensions and common exits only.
    # Source reports explicitly disclaim independent entry boundaries for these rows.
    d='STOCK-LOD-SETTINGS-DETAIL';source=d+'/evidence.json';s=load(source)
    assert s['stock_W134_native_equal'] and s['ordinary_lower_callbacks_all_stubbed']
    rows=s['static']['spans'];assert len(rows)==11
    for i,r in enumerate(rows):
        a=addr(r['start']);n=r['comparison_span_not_function_length'];assert int(r['end_exclusive'],16)==a+n and r['stock_W134_equal']
        anchor(a,source,i,r['name'],r['grade'],n,'ordinary_configuration_internal_route_anchor',
           'Known ordinary internal setting route or existing profile/init extension; not independent function. Physical feature behavior unresolved.')
    count[d]['input_metadata_rows']=len(rows)
    d='STOCK-BATTERY-STATUS-DETAIL';source=d+'/evidence.json';s=load(source)
    assert s['stock_W134_native_equal'] and s['normal_reply_fixture_cases_per_image']==10
    rows=s['static']['spans'];assert len(rows)==5
    for i,r in enumerate(rows):
        a=addr(r['start']);n=int(r['end_exclusive'],16)-a
        assert n>0 and r['stock_W134_equal']
        g='N/B' if r['name']=='ordinary_battery_read_route'else'N'
        anchor(a,source,i,r['name'],g,n,'ordinary_configuration_internal_route_anchor',
          'Existing ordinary battery GET route/common response/return fragment; no independent callable entry or physical battery behavior claim.')
    count[d]['input_metadata_rows']=len(rows)
    reference=load('WHEEL-IDLE-OWNER-REFERENCE/evidence.json')
    assert reference['source_level_reference_only'] and reference['no_firmware_or_device_operations'] and reference['actual_ORCUS_adapter_contract_not_proven'] is True
    assert len(reference['reference_cases'])==10 and reference['measured_physical_latency'] is False
    expected={'STOCK-WHEEL-IDLE-DETAIL':(0,5,5,1),'STOCK-AUX-PRODUCER-DETAIL':(2,0,0,0),
      'STOCK-SAMPLE-IDENTITY-DETAIL':(0,2,3,0),'STOCK-IDLE-LIFECYCLE-DETAIL':(8,2,8,0),
      'STOCK-LOD-SETTINGS-DETAIL':(0,0,11,0),'STOCK-BATTERY-STATUS-DETAIL':(0,0,5,0)}
    for d,n in expected.items():
        c=count[d];assert tuple(c[k]for k in ('new_entry_addresses','existing_entry_refs','new_anchor_addresses','existing_anchor_refs'))==n,(d,c)
    assert len(by)==214 and len(anchor_by)==50 and len(promoted)==1
    assert not set(by)&set(anchor_by)
    entries=sorted(by.values(),key=lambda e:(e['image_role'],addr(e['entry_address'])))
    anchors=sorted(anchor_by.values(),key=lambda a:(a['image_role'],int(a['address'],16)))
    for a in anchors:a['same_address_independent_catalogued']=False
    # Old supplemental spans and all explicitly declared anchors are included only in the
    # comparison-area union separate from independent entry spans.
    aux=old['preserved_v2_supplemental_references']['auxiliary_ordinary_USB']['refs']
    overview=[]
    for role in (MOUSE,RX,APP):
        items=[e for e in entries if e['image_role']==role]
        ivs=[conv(iv)for e in items for iv in e['selected_source_intervals']]
        extras=[conv(iv)for a in anchors if a['image_role']==role for iv in a['selected_source_intervals']]
        if role==MOUSE:extras.extend(conv(iv)for r in aux for iv in r['selected_source_intervals'])
        nbytes=roles[role]['known_original_defined_record_bytes']
        stats=[]
        for group in sorted({e['canonical_subsystem']for e in items}):
            sub=[e for e in items if e['canonical_subsystem']==group]
            ss=[conv(iv)for e in sub for iv in e['selected_source_intervals']]
            stats.append(dict(subsystem=group,unique_entry_addresses=len(sub),
                scope_type_counts=dict(Counter(e['scope_type']for e in sub)),
                evidence_flag_counts=dict(Counter(f for e in sub for f in e['normalized_evidence'])),
                independent_catalogue_span_union_bytes=area(ss)if ss else None))
        overview.append(dict(image_role=role,stock_sha256=roles[role]['stock_sha256'],known_original_defined_record_bytes=nbytes,
            unique_entry_addresses=len(items),scope_type_counts=dict(Counter(e['scope_type']for e in items)),
            complete_trivial_return_count=sum(e['complete_function']for e in items),complete_nontrivial_functions_proven=0,
            evidence_flag_counts=dict(Counter(f for e in items for f in e['normalized_evidence'])),
            independent_catalogue_span_union_bytes=area(ivs)if ivs else None,
            including_declared_anchor_and_auxiliary_spans_union_bytes=area(ivs+extras)if ivs or extras else None,
            independent_catalogue_span_to_defined_image_bytes_reference_only=area(ivs)/nbytes if ivs else None,
            declared_nonentry_anchors=sum(a['image_role']==role for a in anchors),
            span_note='Defined bytes include code/data/tables. Finite comparison area only; never a whole decompilation ratio.',
            subsystem_stats=stats))
    gaps=json.loads((HERE/'gaps.json').read_text('utf-8-sig'))
    for g in gaps:
        for p in g['local_evidence']:assert (R/p).is_file(),p
    print(json.dumps(dict(schema_version=4,base_snapshot='STOCK-FUNCTION-MAP-MASTER-V3/master.json',source_pins=PINS,
      input_manifest_integrity=manifests,source_deltas={d:dict(c)for d,c in count.items()},
      new_independent_mouse_entry_addresses=10,new_independent_receiver_entry_addresses=0,
      source_input_metadata_row_count=sum(c['input_metadata_rows']for c in count.values()),
      incremental_independent_entry_refs=sum(c['new_entry_addresses']+c['existing_entry_refs']for c in count.values()),
      reused_existing_entry_refs=sum(c['existing_entry_refs']for c in count.values()),
      unique_entry_addresses=len(entries),active_nonentry_anchors=len(anchors),
      incremental_new_nonentry_anchor_addresses=sum(c['new_anchor_addresses']for c in count.values()),
      existing_anchor_refs=sum(c['existing_anchor_refs']for c in count.values()),
      prior_pointer_promotions=promoted,scope_or_evidence_flag_upgrades=upgrades,
      alternate_idle_static_prefix_counted_as_anchor=True,LOD_and_battery_internal_routes_counted_as_anchors=True,
      complete_trivial_functions=1,complete_nontrivial_functions_proven=0,whole_firmware_function_count=None,
      whole_firmware_decompilation_percentage=None,total_known_defined_stock_image_bytes=sum(r['known_original_defined_record_bytes']for r in roles.values()),
      image_overview=overview,coverage_type_definition=old['coverage_type_definition'],unknown_images=old['unknown_images'],
      catalogue=entries,nonentry_anchors=anchors,gaps=gaps,
      source_reference_only=[old['source_reference_only'],dict(path='WHEEL-IDLE-OWNER-REFERENCE/REPORT.md',offline_reference_cases=10,
        model_only=True,original_firmware_entries_added=0,physical_tested=False)],
      prior_v3_snapshot_notes='Existing source rows retained in entry records; V3 immutable snapshot includes base auxiliary supplemental evidence and earlier model source reference.',
      preserved_v2_supplemental_references=old['preserved_v2_supplemental_references'],
      no_firmware_read=True,no_device_io=True,no_firmware_output=True),indent=2,ensure_ascii=True))
if __name__=='__main__':main()

