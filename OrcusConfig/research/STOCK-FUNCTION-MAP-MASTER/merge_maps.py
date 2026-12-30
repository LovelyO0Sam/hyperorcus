"""Merge existing verified ordinary maps only. No firmware/EXE reading, emulation or device IO."""
from pathlib import Path
from collections import defaultdict,Counter
import hashlib,json
HERE=Path(__file__).resolve().parent
R=HERE.parent
MOUSE='mouse_cpurad';RECEIVER='receiver_cpurad';APP='receiver_cpuapp'
COPIES=((0x0e08a570,0x23001c58,0x4d88),(0x0e08f2f8,0x230069e0,0x2b98))
NAMES=('STOCK-IMAGE-COVERAGE','STOCK-FUNCTION-MAP-USB','STOCK-FUNCTION-MAP-RECEIVER','STOCK-FUNCTION-MAP-RECEIVER-APP')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text('utf-8-sig'))
def rel(p):return p.relative_to(R).as_posix()
def verified_dir(n):
    # Check prior map artifact integrity without rerunning its firmware tools.
    p=R/n;out=[]
    for line in (p/'SHA256SUMS.txt').read_text('utf-8-sig').splitlines():
        h,f=line.split('  ',1)
        assert len(h)==64 and Path(f).name==f and f not in ('','.','..')
        assert sha(p/f)==h,(n,f)
        out.append(rel(p/f))
    return dict(directory=n,manifest_sha256=sha(p/'SHA256SUMS.txt'),files_verified=len(out))
def address(v):return int(v,16)&~1
def merge_intervals(s):
    out=[]
    for a,b in sorted(s):
        if out and a<=out[-1][1]:out[-1]=(out[-1][0],max(out[-1][1],b))
        else:out.append((a,b))
    return sum(b-a for a,b in out)
def src_mouse(a,n):
    for s,d,m in COPIES:
        if d<=a<d+m:
            assert a+n<=d+m
            return s+a-d
    return a
def receiver_group(r):
    id=r['id']
    if id in ('reset_six_rings','ring_init','ordinary_worker_start','class_init_register','register_dispatch','register_native','class_enable','class_disable','readiness','class_lookup'):
        return 'lifecycle'
    if id in ('rate_divisor','rate_mode','alternate_push','alternate_service','sof_wrapper'):
        return 'timing'
    if id in ('worker','fifo_get','source_release','notify_after_admission','notify_event','adapter','ring_push','ring_peek','ring_pop','first_ring_service'):
        return 'source'
    if id in ('generic_in_complete','complete_free','app_complete_veneer','complete_ring'):
        return 'usb_completion'
    return 'usb'
def source_meta(path,index,alias,grade,flags,group,scope,n,evidence,inputs,outputs,limit):
    return dict(source_file=path,record_index=index,alias=alias,original_evidence_grade=grade,
                normalized_evidence=sorted(set(flags)),subsystem=group,coverage_type=scope,
                selected_span_bytes=n,evidence_reference=evidence,ordinary_inputs=inputs,ordinary_outputs=outputs,unverified=limit)
def main():
    verified=[verified_dir(n)for n in NAMES]
    p=R/'STOCK-IMAGE-COVERAGE/inventory.json';inv=load(p)
    images={r['role']:r for r in inv['images']}
    assert set(images)=={MOUSE,RECEIVER,APP}
    mpath=R/'STOCK-FUNCTION-MAP-MOUSE/functions.json';m=load(mpath)
    ubpath=R/'STOCK-FUNCTION-MAP-USB/catalog.json';ub=load(ubpath)
    upath=R/'STOCK-FUNCTION-MAP-USB/evidence.json';u=load(upath)
    rpath=R/'STOCK-FUNCTION-MAP-RECEIVER/catalog.json';r=load(rpath)
    a=load(R/'STOCK-FUNCTION-MAP-RECEIVER-APP/evidence.json')
    prior_pin={s['path']:s['sha256']for s in inv['ordinary_mouse_map']['sources']}
    assert prior_pin['research/'+rel(mpath)]==sha(mpath)
    assert prior_pin['research/'+rel(ubpath)]==sha(ubpath)
    assert prior_pin['research/'+rel(upath)]==sha(upath)
    assert u['stock_sha256']==images[MOUSE]['sha256']
    assert r['stock_sha256']==images[RECEIVER]['sha256']
    assert a['stock_cpuapp']['sha256']==images[APP]['sha256'] and a['cpuapp_function_catalogue']==[]
    assert m['count_catalogued_function_entries']==len(m['functions'])==80
    assert u['metrics']['catalogued_entry_points']==len(ub)==32 and len(r['functions'])==37
    by=defaultdict(list)
    def add(role,addr,meta):
        key=(role,images[role]['sha256'],address(addr))
        by[key].append(meta)
    for i,row in enumerate(m['functions']):
        g=row['grade']
        flags={'N':['native_replay'],'N+':['native_replay','new_bounded_arithmetic'],
               'S':['static'],'B':['external_boundary']}[g]
        n=row['comparison_span_not_function_size']
        # Compare spans establish local bytes, never entire function body.
        flags+=['bounded_static_span']
        if row['name']=='mouse_sof_noop':
            assert row['address']=='0x0e080596' and n==2 and row['first_instruction_class']=='bx'
            scope='complete_trivial_return'
        elif g=='B':scope='external_boundary'
        else:scope='bounded_entry_or_block'
        add(MOUSE,row['address'],source_meta(rel(mpath),i,row['name'],g,flags,row['group'],scope,n,
             row['evidence'],row['inputs'],row['outputs'],row['unknown']))
    for i,row in enumerate(ub):
        level=row['level'];flags=[]
        if 'D' in level:flags.append('static')
        if level=='B-boundary':flags.append('external_boundary')
        elif 'B' in level:flags.append('native_replay')
        n=row['verified_span_bytes']
        if n is not None:flags.append('bounded_static_span')
        if row['address']=='0xe080596':
            assert n==2 and level=='D+B';scope='complete_trivial_return'
        elif level=='B-boundary':scope='external_boundary'
        elif n is None:scope='localized_entry_without_span'
        else:scope='bounded_entry_or_block'
        sg={'configuration':'settings','lifecycle':'lifecycle'}.get(row['phase'],'usb')
        add(MOUSE,row['address'],source_meta(rel(ubpath),i,row['role'],level,flags,sg,scope,n,
              row['evidence'],row['input'],row['output'],row['excluded']))
    for i,row in enumerate(r['functions']):
        grade=row['evidence'];flags=[]
        translate={'N':'native_replay','S':'static','B':'external_boundary','P':'inherited_ordinary_record'}
        flags=[translate[x]for x in grade]
        # Receiver map explicitly excludes full function coverage; no byte spans given.
        scope='external_boundary' if 'B'in grade else 'localized_entry_without_span'
        add(RECEIVER,row['entry'],source_meta(rel(rpath),i,row['id'],grade,flags,receiver_group(row),
              scope,None,'RECEIVER map catalog / existing native-evidence / call graph',
              row['input'],row['output'],row['limit']))
    priority=['complete_trivial_return','bounded_entry_or_block','localized_entry_without_span','external_boundary']
    entries=[]
    spans_by_role=defaultdict(list);spans_by_group=defaultdict(list)
    for (role,digest,addr),sources in sorted(by.items(),key=lambda v:(v[0][0],v[0][2])):
        kinds=sorted({s['coverage_type']for s in sources},key=priority.index)
        best=kinds[0];tags=sorted({s['subsystem']for s in sources})
        # First source is canonical grouping for deduplicated rows; retain all original groups.
        group=sources[0]['subsystem']
        local=[]
        for s in sources:
            n=s['selected_span_bytes']
            if n is not None:
                assert role==MOUSE and n>0
                source=src_mouse(addr,n)
                assert int(images[role]['address_begin'],16)<=source<source+n<=int(images[role]['address_end_exclusive'],16)
                local.append((source,source+n));spans_by_role[role].append(local[-1]);spans_by_group[role,group].append(local[-1])
        entries.append(dict(image_role=role,stock_sha256=digest,entry_address=hex(addr),
              canonical_subsystem=group,all_subsystem_labels=tags,scope_type=best,
              scopes_reported_by_sources=kinds,normalized_evidence=sorted({f for s in sources for f in s['normalized_evidence']}),
              complete_function=(best=='complete_trivial_return'),source_records=sources,
              selected_source_intervals=[dict(begin=hex(a),end_exclusive=hex(b))for a,b in sorted(set(local))]))
    assert len(entries)==134 and sum(e['image_role']==MOUSE for e in entries)==97
    assert sum(e['image_role']==RECEIVER for e in entries)==37
    assert sum(e['image_role']==APP for e in entries)==0
    assert sum(e['complete_function']for e in entries)==1
    assert merge_intervals(spans_by_role[MOUSE])==inv['ordinary_mouse_map']['distinct_bytes_in_existing_selected_span_unions']==6856
    overview=[]
    for role in (MOUSE,RECEIVER,APP):
        items=[e for e in entries if e['image_role']==role]
        stats=[]
        for group in sorted({e['canonical_subsystem']for e in items}):
            subset=[e for e in items if e['canonical_subsystem']==group]
            stats.append(dict(subsystem=group,unique_entry_addresses=len(subset),
                  scope_type_counts=dict(Counter(e['scope_type']for e in subset)),
                  evidence_flag_counts=dict(Counter(f for e in subset for f in e['normalized_evidence'])),
                  bounded_selected_span_union_bytes=(merge_intervals(spans_by_group[role,group]) if spans_by_group[role,group] else None)))
        overview.append(dict(image_role=role,stock_sha256=images[role]['sha256'],
              known_original_defined_record_bytes=images[role]['defined_record_bytes'],
              unique_entry_addresses=len(items),complete_trivial_return_count=sum(e['complete_function']for e in items),
              complete_nontrivial_function_count_proven=0,scope_type_counts=dict(Counter(e['scope_type']for e in items)),
              evidence_flag_counts=dict(Counter(f for e in items for f in e['normalized_evidence'])),
              selected_span_union_bytes=(merge_intervals(spans_by_role[role]) if spans_by_role[role] else None),
              selected_span_scope_note='Only declared bounded source bytes in existing maps; includes boundary prefixes, not a measure of complete code reconstruction',
              subsystem_stats=stats))
    vp=R/'RECEIVER-VERSION-CHECK/version-evidence.json';vv=load(vp)
    assert vv['matching_r38_plain_hex_paths']==[] and not vv['r38_full_source_message_drop_directly_replayed']
    gaps=load(HERE/'gaps.json')
    for item in gaps:
        for link in item['local_evidence']:
            assert (R/link).is_file(),link
    out=dict(schema_version=1,scope='existing verified ordinary maps metadata only',
        snapshot_sources_verified=verified,mouse_detail_in_progress_not_included=True,
        source_pins=[dict(path=rel(p),sha256=sha(p))for p in (mpath,ubpath,upath,rpath,R/'STOCK-FUNCTION-MAP-RECEIVER-APP/evidence.json',R/'STOCK-IMAGE-COVERAGE/inventory.json',vp)],
        image_overview=overview,counts=dict(source_rows=149,duplicated_mouse_addresses=15,unique_entry_addresses=134,
                complete_trivial_functions=1,complete_nontrivial_functions_proven=0,
                whole_firmware_function_count=None,whole_firmware_decompilation_percentage=None),
        coverage_type_definition={
            'complete_trivial_return':'Confirmed one-instruction return of installed ordinary mouse SOF callback only. No claim for full subsystem.',
            'bounded_entry_or_block':'Explicit selected ordinary byte span; function remainder or callers may remain unknown.',
            'localized_entry_without_span':'Existing ordinary entry/function behavior identified; no declared span length, no complete body claimed.',
            'external_boundary':'Original external service boundary identified; not proof of inside implementation.'},
        evidence_notes='Flags overlap and must not be added as entry counts. Labels differ across source maps; preserved per source. Receiver has no explicitly declared comparable lengths.',
        unknown_images=dict(mouse_cpuapp='not in scoped documented original application inputs',receiver_cpuapp='image present; zero ordinary function entries proven',R38_receiver_cpurad='matching plain published image not found in earlier declared paths; stock evidence not direct R38 execution'),
        gaps=gaps,catalogue=entries,no_firmware_reparse=True,no_device_io=True,no_firmware_output=True)
    print(json.dumps(out,indent=2,ensure_ascii=True))
if __name__=='__main__':main()
