"""V3 pinned, read-only metadata merger. Never reads firmware or queries hardware."""
from pathlib import Path
from collections import Counter
from copy import deepcopy
import hashlib,json,re
HERE=Path(__file__).resolve().parent
R=HERE.parent
MOUSE='mouse_cpurad';RECEIVER='receiver_cpurad';APP='receiver_cpuapp'
COPIES=((0x0e08a570,0x23001c58,0x4d88),(0x0e08f2f8,0x230069e0,0x2b98))
PRIORITY=('complete_trivial_return','bounded_entry_or_block','localized_entry_without_span','external_boundary')
PINS={
'STOCK-FUNCTION-MAP-MASTER-V2/master.json':'3d56afd98a00b3f63cfcef191c9325c4d6d25fb81f7e12142829c25e28d70fe8',
'STOCK-FUNCTION-MAP-MASTER-V2/gaps.json':'4eba0b6a87b552f804dbf22b3f09d119add937c8b63d04ef0a88d8a1ef06259b',
'STOCK-BUTTON-TIMING-DETAIL/evidence.json':'2e564a72e58df7820ca54d779c02a1c46229945c22721c24f9d3365c1d98e35c',
'STOCK-BUTTON-TIMING-DETAIL/REPORT.md':'7447678e8da7176e8af35473e73a65e49e4969edfa372a67196203f70c9e4ac7',
'STOCK-BUTTON-TIMING-DETAIL/verify.log':'a0b08109f07a8505fd40caea4688610474459f6ce5afd646578af5c76134c17a',
'STOCK-BUTTON-RECOVERY-DETAIL/evidence.json':'1d475b6f9d0513d91a65d6c85c017789173432f9fbf09edc5780cd53803a6586',
'STOCK-BUTTON-RECOVERY-DETAIL/REPORT.md':'d4a09533243afa8c6eed40eb008ecb9aadfb91d14cdeec39d005e8eb4c926f62',
'STOCK-BUTTON-RECOVERY-DETAIL/verify.log':'851c7beb9d45d8e64c01eebfaf91f57503db78e1fd4d74086856035107ce54b8',
'STOCK-WHEEL-FUNCTION-DETAIL/evidence.json':'6b02bf1bd0cb6d0686734705b61595b1d38fe94e69cd93bc8d2e79516d1c92e0',
'STOCK-WHEEL-FUNCTION-DETAIL/REPORT.md':'52f14e90c3a383592a6407d78f2af1e884c788bdbb932a68e600e171cae074bd',
'STOCK-WHEEL-FUNCTION-DETAIL/verify.log':'c588602a7694a39d16eb089e50821ee00f00685fcd82a06af8df1c43c44422ac',
'RECEIVER-RATE-MAP/native-evidence.json':'59a3122c437bfe49e3075cf1a664b3624a36082eb984c4da77e01114920bb4c5',
'RECEIVER-RATE-MAP/supplement.json':'0da965df000b8ce738adda3c4f126001c0cc6f4be8af587fd94d52782b6bcdfb',
'RECEIVER-SOURCE-DETAIL/native-evidence.json':'718cb0944ef0a9b294ff6796c482b631df0bd2ee8a542d609953db6f04aa9266',
'RECEIVER-SOURCE-DETAIL/supplement.json':'55ed55b9e5eb87367ac5d2613fc9447ed486c74d3dd44ac2f3ce9616484ed5d8',
'RECEIVER-RATE-TRANSITION-REFERENCE/manifest.json':'2e0bde33effaf56292d68ae566aca009c771709e6914f21aac8816fd567f52da'}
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
def main():
    for p,h in PINS.items():assert sha(R/p)==h,p
    manifests=[manifest(d)for d in ('STOCK-FUNCTION-MAP-MASTER-V2','RECEIVER-RATE-MAP','RECEIVER-SOURCE-DETAIL','RECEIVER-RATE-TRANSITION-REFERENCE')]
    old=load('STOCK-FUNCTION-MAP-MASTER-V2/master.json')
    roles={x['image_role']:x for x in old['image_overview']}
    by={(e['image_role'],e['stock_sha256'],addr(e['entry_address'])):deepcopy(e) for e in old['catalogue']}
    assert len(by)==164
    for role in (MOUSE,RECEIVER,APP):
        assert sum(k[0]==role for k in by)==roles[role]['unique_entry_addresses']
    anchors=deepcopy(old['nonentry_anchors'])
    counts={}
    upgrades=[]
    def key(role,a):return role,roles[role]['stock_sha256'],a
    def record_count(d,kind):counts.setdefault(d,Counter())[kind]+=1
    def anchor(role,a,kind,label,source,grade,scope,intervals):
        # Data locations are kept exact, not normalized into Thumb entry addresses.
        anchors.append(dict(image_role=role,stock_sha256=roles[role]['stock_sha256'],address=hex(a),
            kind=kind,label=label,source_file=source,grade=grade,scope_note=scope,
            selected_source_intervals=intervals,count_as_function=False))
        record_count(source.split('/')[0],'nonentry_anchor_rows')
    def add(role,a,rec,intervals):
        k=key(role,a);d=rec['source_file'].split('/')[0]
        if k in by:
            e=by[k]
            previous=e['scope_type']
            flags=set(e['normalized_evidence'])
            e['source_records'].append(rec)
            e['scopes_reported_by_sources']=sorted(set(e['scopes_reported_by_sources']+[rec['coverage_type']]),key=PRIORITY.index)
            e['scope_type']=e['scopes_reported_by_sources'][0]
            e['normalized_evidence']=sorted(flags|set(rec['normalized_evidence']))
            e['all_subsystem_labels']=sorted(set(e['all_subsystem_labels']+[rec['subsystem']]))
            e['selected_source_intervals']=unique_intervals(e['selected_source_intervals']+intervals)
            record_count(d,'existing_entry_refs')
            if previous!=e['scope_type'] or set(e['normalized_evidence'])!=flags:
                upgrades.append(dict(image_role=role,address=hex(a),source=rec['source_file'],prior_scope=previous,
                    new_scope=e['scope_type'],added_evidence_flags=sorted(set(e['normalized_evidence'])-flags)))
        else:
            record_count(d,'new_entry_addresses')
            by[k]=dict(image_role=role,stock_sha256=k[1],entry_address=hex(a),
                canonical_subsystem=rec['subsystem'],all_subsystem_labels=[rec['subsystem']],scope_type=rec['coverage_type'],
                scopes_reported_by_sources=[rec['coverage_type']],normalized_evidence=rec['normalized_evidence'],
                complete_function=False,source_records=[rec],selected_source_intervals=intervals)
    specs=[
      ('STOCK-BUTTON-TIMING-DETAIL',12,'button',set(),'compared_span_not_function_length','equal'),
      ('STOCK-BUTTON-RECOVERY-DETAIL',25,'button',{'ordinary_shutdown_button_cleanup_call'},'comparison_span_not_function_length','stock_W134_equal'),
      ('STOCK-WHEEL-FUNCTION-DETAIL',7,'wheel',{'ordinary_wheel_state_literals','ordinary_phase_history_classifier_anchor','ordinary_optional_wheel_gate_anchor','ordinary_wheel_worker_signed_delta_anchor','ordinary_timer_wheel_dispatch_anchor'},'comparison_span_not_function_length',None)]
    for d,n,group,excluded,nkey,eq in specs:
        source=d+'/evidence.json'
        ev=load(source)
        assert ev['static'].get('stock_W134_identical',ev.get('stock_W134_identical',ev.get('both_images_identical')))
        rows=ev['static']['entries']
        assert len(rows)==n
        for i,row in enumerate(rows):
            a=addr(row['address']);n=row[nkey];g=row['grade'];name=row['name']
            assert n>0 and (not eq or row[eq])
            iv=interval(a,n)
            if name in excluded:
                kind='ordinary_data_literal_anchor' if 'literals'in name else 'ordinary_branch_or_callsite_anchor'
                anchor(MOUSE,a,kind,name,source,g,row['meaning']+'; no independent entry claim',[iv])
                continue
            flags=['bounded_static_span']+(['native_replay']if g in ('N','N+') else ['static']if g=='S' else ['external_boundary'])
            rec=dict(source_file=source,record_index=i,alias=name,original_evidence_grade=g,normalized_evidence=flags,
                subsystem=group,coverage_type='external_boundary'if g=='B'else'bounded_entry_or_block',selected_span_bytes=n,
                evidence_reference=d+'/REPORT.md and evidence.json',ordinary_outputs=row['meaning'],
                unverified='Scoped comparison and normal fixture only; no physical timing or full function-body coverage.')
            add(MOUSE,a,rec,[iv])
        counts[d]['input_metadata_rows']=len(rows)
    rate=load('RECEIVER-RATE-MAP/supplement.json')
    rate_ev=load('RECEIVER-RATE-MAP/native-evidence.json')
    # This normal rate source is documented as stock CPURAD only.
    # The known native-evidence stock digest plus manifest anchors role.
    assert rate_ev['stock_sha256']==roles[RECEIVER]['stock_sha256']=='3c78ed550e27544dda29ad9ac573768f2088fd6fc899fa7114a72496266bf4d3'
    assert rate_ev['physical_tested'] is False and rate_ev['device_access'] is False
    assert len(rate_ev['rate_matrix'])==5 and len(rate_ev['transitions'])==5
    assert len(rate['functions'])==6
    source='RECEIVER-RATE-MAP/supplement.json'
    def rflags(g):
        return sorted(set({'N':'native_replay','S':'static','B':'external_boundary','P':'inherited_ordinary_record'}[x]for x in g))
    for i,row in enumerate(rate['functions']):
        g=row['evidence'];a=int(row.get('entry',row.get('address')),16);kind=row['kind']
        if kind in ('known normal RAM byte','localized ordinary instruction span'):
            anchor(RECEIVER,a,'ordinary_data_byte_anchor'if 'RAM byte'in kind else'ordinary_branch_or_callsite_anchor',
                row['id'],source,g,row['limit']+'; no independent callable entry established',[])
            continue
        rec=dict(source_file=source,record_index=i,alias=row['id'],original_evidence_grade=g,normalized_evidence=rflags(g),
            subsystem='timing',coverage_type='localized_entry_without_span',selected_span_bytes=None,
            evidence_reference='RECEIVER-RATE-MAP/README.md and native-evidence.json',
            ordinary_inputs=row['input'],ordinary_outputs=row['output'],unverified=row['limit'])
        add(RECEIVER,addr(hex(a)),rec,[])
    counts['RECEIVER-RATE-MAP']['input_metadata_rows']=6
    source='RECEIVER-SOURCE-DETAIL/supplement.json'
    rs=load(source);rse=load('RECEIVER-SOURCE-DETAIL/native-evidence.json')
    assert rs['stock_sha256']==rse['stock_sha256']==roles[RECEIVER]['stock_sha256']
    assert rs['hardware_tested'] is False and rse['physical_tested'] is False
    assert len(rs['entries'])==13
    for i,row in enumerate(rs['entries']):
        entry=row['entry'];aa=[addr(x)for x in re.findall(r'0[xX][0-9a-fA-F]+',entry)]
        assert aa
        g=row['grade']
        common=dict(source_file=source,record_index=i,alias=row['name'],original_evidence_grade=g,normalized_evidence=rflags([g]),
            subsystem='source',coverage_type='external_boundary'if g=='B'else'localized_entry_without_span',
            selected_span_bytes=None,evidence_reference='RECEIVER-SOURCE-DETAIL/README.md and native-evidence.json',
            ordinary_outputs=row['behavior'],unverified=row['unknown'])
        if 'branch' in entry or 'wrapper mode' in entry:
            # These two rows describe branches of already-indexed internal put. No localized branch address given.
            assert len(aa)==1 and key(RECEIVER,aa[0]) in by
            e=by[key(RECEIVER,aa[0])]
            e.setdefault('supplementary_ordinary_evidence',[]).append(dict(common,record_scope='same-entry control branch; no new address',no_independent_function_count=True))
            record_count('RECEIVER-SOURCE-DETAIL','same_entry_branch_rows')
            continue
        for k,a in enumerate(aa):
            rec=dict(common)
            if len(aa)>1:
                assert ' -> 'in entry and len(aa)==2
                # Known ordinary callable veneer or caller and the called native entry are separately located.
                # Their relation is not a claim of two complete implementations.
                rec['entry_relation']='known ordinary caller/veneer'if k==0 else'known ordinary called entry'
                rec['related_entry']=hex(aa[1-k])
            add(RECEIVER,a,rec,[])
    counts['RECEIVER-SOURCE-DETAIL']['input_metadata_rows']=13
    ref=load('RECEIVER-RATE-TRANSITION-REFERENCE/manifest.json')
    assert ref['model_only'] and not ref['physical_tested'] and not ref['device_access'] and not ref['firmware_included']
    assert ref['tests']==5
    deltas={d:dict(c)for d,c in counts.items()}
    expected={'STOCK-BUTTON-TIMING-DETAIL':(5,7,0),'STOCK-BUTTON-RECOVERY-DETAIL':(24,0,1),
        'STOCK-WHEEL-FUNCTION-DETAIL':(0,2,5),'RECEIVER-RATE-MAP':(1,2,3),'RECEIVER-SOURCE-DETAIL':(10,5,0)}
    for d,(n,e,a)in expected.items():
        assert (counts[d]['new_entry_addresses'],counts[d]['existing_entry_refs'],counts[d]['nonentry_anchor_rows'])==(n,e,a),(d,counts[d])
    assert len(by)==204 and len(anchors)==19
    assert len({(a['image_role'],a['stock_sha256'],a['address'],a['kind'])for a in anchors})==len(anchors)
    for a in anchors:
        a['same_address_independent_catalogued']=key(a['image_role'],int(a['address'],16)) in by
    entries=sorted(by.values(),key=lambda e:(e['image_role'],addr(e['entry_address'])))
    old_aux=old['separate_completed_evidence']['auxiliary_ordinary_USB']['refs']
    overview=[]
    for role in (MOUSE,RECEIVER,APP):
        items=[e for e in entries if e['image_role']==role]
        declared=[conv(x)for e in items for x in e['selected_source_intervals']]
        extras=[conv(x)for a in anchors if a['image_role']==role for x in a['selected_source_intervals']]
        if role==MOUSE:extras.extend(conv(x)for r in old_aux for x in r['selected_source_intervals'])
        nbytes=roles[role]['known_original_defined_record_bytes']
        stats=[]
        for group in sorted({e['canonical_subsystem']for e in items}):
            subset=[e for e in items if e['canonical_subsystem']==group]
            ss=[conv(iv)for e in subset for iv in e['selected_source_intervals']]
            stats.append(dict(subsystem=group,unique_entry_addresses=len(subset),
                scope_type_counts=dict(Counter(e['scope_type']for e in subset)),
                evidence_flag_counts=dict(Counter(f for e in subset for f in e['normalized_evidence'])),
                independent_catalogue_span_union_bytes=area(ss)if ss else None))
        overview.append(dict(image_role=role,stock_sha256=roles[role]['stock_sha256'],known_original_defined_record_bytes=nbytes,
            unique_entry_addresses=len(items),scope_type_counts=dict(Counter(e['scope_type']for e in items)),
            complete_trivial_return_count=sum(e['complete_function']for e in items),complete_nontrivial_functions_proven=0,
            evidence_flag_counts=dict(Counter(f for e in items for f in e['normalized_evidence'])),
            independent_catalogue_span_union_bytes=area(declared)if declared else None,
            including_declared_anchor_and_auxiliary_spans_union_bytes=area(declared+extras)if declared or extras else None,
            independent_catalogue_span_to_defined_image_bytes_reference_only=area(declared)/nbytes if declared else None,
            declared_nonentry_anchors=sum(a['image_role']==role for a in anchors),
            span_note='Defined image bytes include code/data/tables; ratios are selected comparison-area references only, not decompilation percentage.',subsystem_stats=stats))
    gaps=json.loads((HERE/'gaps.json').read_text('utf-8-sig'))
    for g in gaps:
        for p in g['local_evidence']:assert (R/p).is_file(),p
    data=dict(schema_version=3,base_snapshot='STOCK-FUNCTION-MAP-MASTER-V2/master.json',
        source_pins=PINS,input_manifest_integrity=manifests,
        source_input_metadata_row_count=sum(c['input_metadata_rows']for c in counts.values()),
        new_independent_entry_refs=sum(c['new_entry_addresses']+c['existing_entry_refs']for c in counts.values()),
        reused_existing_entry_refs=sum(c['existing_entry_refs']for c in counts.values()),
        new_independent_mouse_entries=29,new_independent_receiver_entries=11,unique_entry_addresses=204,
        anchors_not_independent_count=19,added_nonentry_anchor_rows=9,same_entry_branch_rows_unlocalized=2,
        normalized_entry_reference_count_cumulative=old['source_rows_independent_catalogues']+56,
        source_deltas=deltas,evidence_or_scope_upgrades=upgrades,
        complete_trivial_functions=1,complete_nontrivial_functions_proven=0,whole_firmware_function_count=None,
        whole_firmware_decompilation_percentage=None,total_known_defined_stock_image_bytes=sum(r['known_original_defined_record_bytes']for r in roles.values()),
        image_overview=overview,coverage_type_definition=old['coverage_type_definition'],unknown_images=old['unknown_images'],
        gaps=gaps,catalogue=entries,nonentry_anchors=anchors,
        source_reference_only=dict(path='RECEIVER-RATE-TRANSITION-REFERENCE/README.md',offline_tests=5,model_only=True,
            original_firmware_entries_added=0,physical_tested=False,firmware_included=False),
        preserved_v2_supplemental_references=old['separate_completed_evidence'],
        snapshot_exclusion='STOCK-WHEEL-IDLE-DETAIL unfinished at V3 assignment cutoff, not consumed',
        no_firmware_read=True,no_device_io=True,no_firmware_output=True)
    print(json.dumps(data,indent=2,ensure_ascii=True))
if __name__=='__main__':main()

