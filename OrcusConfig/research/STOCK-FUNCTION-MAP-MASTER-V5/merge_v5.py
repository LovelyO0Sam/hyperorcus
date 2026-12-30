"""V5 immutable master index; consumes existing ordinary metadata only.
No firmware image load, disassembly, device, original files modified, or upstream polling.
"""
from pathlib import Path
from collections import Counter
from copy import deepcopy
import hashlib,json
HERE=Path(__file__).resolve().parent;R=HERE.parent
MOUSE='mouse_cpurad';RX='receiver_cpurad';APP='receiver_cpuapp'
COPIES=((0x0e08a570,0x23001c58,0x4d88),(0x0e08f2f8,0x230069e0,0x2b98))
PRIORITY=('complete_trivial_return','complete_trivial_getter','bounded_entry_or_block','localized_entry_without_span','external_boundary')
PINS={
  "STOCK-USER-STATUS-DETAIL/evidence.json": "06a5e254148763f98d16b62306430b506d9b5483672b7f8656befdf3474d4fc5",
  "STOCK-USER-STATUS-DETAIL/FUNCTION-USER-STATUS-INDEX.md": "2e77986378cfc5d0048ff09dabe09d11403992e5d94eb1af0428e3a7f1fc899c",
  "STOCK-USER-STATUS-DETAIL/REPORT.md": "62c0b79f52fd1a0aa709306f81010f3794be688d400e6fa031f434d7f626c0e0",
  "STOCK-USER-STATUS-DETAIL/verify.log": "531ceff13ada11d1baf5223af68d73622bc76144890b05080e82f9998e732d54",
  "STOCK-PROFILE-SAVE-DETAIL/evidence.json": "5a8cb7668c20bcb4265cf91aadb90f619c2c794726f92b437e61aed832bb42c8",
  "STOCK-PROFILE-SAVE-DETAIL/FUNCTION-PROFILE-SAVE-INDEX.md": "9ba7cd1f080a0fe61aa144cee792638bca27c4942b8ee38af4bc0c21a50b4ad3",
  "STOCK-PROFILE-SAVE-DETAIL/REPORT.md": "e7c46f364c29b0a962b633e937ee3429d9664fe23a2d0d21985ecdc332d2fa8e",
  "STOCK-PROFILE-SAVE-DETAIL/verify.log": "b5937da7db5dcdd3cf59d4bc3059ae0033317deeb36f7e428861d9446f7ed025",
  "STOCK-PROFILE-DEFAULT-DETAIL/evidence.json": "82b6e2e76e28c4c4ae3d4dd3681f8cd39d30d922559bef960eb7f13d40be4b0d",
  "STOCK-PROFILE-DEFAULT-DETAIL/FUNCTION-PROFILE-DEFAULT-INDEX.md": "3e3de1c6785cd38f01d9af228820c88cc10957c06cc07261fefffc81c8d06687",
  "STOCK-PROFILE-DEFAULT-DETAIL/REPORT.md": "e1a467c6e33c6846e53350a7d911bb9184ee2cc3a123c571a54498c9ef130e5f",
  "STOCK-PROFILE-DEFAULT-DETAIL/verify.log": "0ce9f417f2c3b82fadad3440f7040b522fcea08bca29285468bec22079ea97e1",
  "STOCK-ORDINARY-MODE-DETAIL/evidence.json": "550d815425d68b89364d5497658e802dd56edc18650f132cd44fd7f66d68c705",
  "STOCK-ORDINARY-MODE-DETAIL/FUNCTION-ORDINARY-MODE-INDEX.md": "49183b555c5b691c811cf8ef62511aaa68d755f9d15795b027901b1537b51cc3",
  "STOCK-ORDINARY-MODE-DETAIL/REPORT.md": "d57aa62ec28a2ed941447c4139d3ca51be4f6763b8debb1aa1f0388e4fafa438",
  "STOCK-ORDINARY-MODE-DETAIL/verify.log": "2e1bbf341f716cdb33d67e882df7cd18a37a1edce50cffa5d36312f6e5a017ad",
  "STOCK-WIRED-LIFECYCLE-DETAIL/evidence.json": "8c146d87cfefea5611f6bcc8262c8ce5dd6e92d84be74f5e7e9f024c6ab4ed4e",
  "STOCK-WIRED-LIFECYCLE-DETAIL/REPORT.md": "de4cf3bc3623573e2d3a23ddec962b1b5886f1048faa84ed58931d3d022d41ef",
  "STOCK-WIRED-LIFECYCLE-DETAIL/verify.log": "eb3b12bf14b43715b0feedf494486000ba831bc6930b3c1751dfc0f92ac38a69",
  "STOCK-ORDINARY-USB-PROVENANCE/evidence.json": "9a61444926a2451a814b98729293992f647cd53c4663d281d88988ef7fb2dbd6",
  "STOCK-ORDINARY-USB-PROVENANCE/REPORT.md": "2959002b3cf01b3597350c6ba633baea26a51e896fd011018432ae746c2d0bf1",
  "STOCK-ORDINARY-USB-PROVENANCE/verify.log": "c039d1b421c3594b365b7b61e1242e979a0c4d713eb8fa707603d0373db7d758",
  "STOCK-ORDINARY-RTOS-PROVENANCE/evidence.json": "d49d9ee7722c36eaab1cbd55b9fafe1f55a4333d511a97dc8dbabd214e47d236",
  "STOCK-ORDINARY-RTOS-PROVENANCE/FUNCTION-ORDINARY-RTOS-INDEX.md": "e2364bcb8b8a03271d5d5a8c45367478140659d7e265e2f748ba355ee972e50d",
  "STOCK-ORDINARY-RTOS-PROVENANCE/REPORT.md": "ec095df626b1f37e58259d891c877a0130f474de24a03927c911e0eab04557a2",
  "STOCK-ORDINARY-RTOS-PROVENANCE/verify.log": "905cbeb09cbb4053c496912490362c815b7032cf22600fde429f87a8a31f1156",
  "STOCK-FUNCTION-MAP-MASTER-V4/master.json": "b83a4ed7f7a29a64a8a21e0974125e4e5de8c982e25a777316a58eb8d567e008",
  "STOCK-FUNCTION-MAP-MASTER-V4/gaps.json": "caee51578853470da1972bdc84f086ea03206cfbb8ae8c15bfda51a51d9d8263"
}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads((R/p).read_text('utf-8-sig'))
def manifest(d):
    p=R/d;count=0
    for line in (p/'SHA256SUMS.txt').read_text('utf-8-sig').splitlines():
        h,f=line.split('  ',1);assert len(h)==64 and Path(f).name==f and f not in ('.','..')
        assert sha(p/f)==h,(d,f)
        count+=1
    return dict(directory=d,count_verified=count,manifest_sha256=sha(p/'SHA256SUMS.txt'))
def addr(a):return int(a,16)&~1
def conv(r):return int(r['begin'],16),int(r['end_exclusive'],16)
def interval(a,n):
    for s,d,m in COPIES:
        if d<=a<d+m:
            assert a+n<=d+m
            a=s+a-d;break
    assert 0x0e067000<=a<a+n<=0x0e091ea4
    return dict(begin=hex(a),end_exclusive=hex(a+n))
def merged(ss):
    out=[]
    for a,b in sorted(set(ss)):
        assert a<b
        if out and a<=out[-1][1]:out[-1]=(out[-1][0],max(b,out[-1][1]))
        else:out.append((a,b))
    return out
def area(ss):return sum(b-a for a,b in merged(ss))
def unique_intervals(xs):return [dict(begin=hex(a),end_exclusive=hex(b))for a,b in sorted(set(conv(x)for x in xs))]
def flags(g,n):
    out=[]
    if n:out+=['bounded_static_span']
    if 'N' in g:out+=['native_replay']
    if 'S' in g:out+=['static']
    if 'B' in g:out+=['external_boundary']
    return sorted(set(out))
def main():
    for p,h in PINS.items():assert sha(R/p)==h,p
    intact=[manifest(d)for d in ('STOCK-FUNCTION-MAP-MASTER-V4','STOCK-WIRED-LIFECYCLE-DETAIL','STOCK-ORDINARY-USB-PROVENANCE')]
    old=load('STOCK-FUNCTION-MAP-MASTER-V4/master.json')
    roles={r['image_role']:r for r in old['image_overview']}
    by={(e['image_role'],e['stock_sha256'],addr(e['entry_address'])):deepcopy(e)for e in old['catalogue']}
    anchor_by={(a['image_role'],a['stock_sha256'],int(a['address'],16)):deepcopy(a)for a in old['nonentry_anchors']}
    assert len(by)==214 and len(anchor_by)==50
    count={};upgrades=[];promoted=[]
    def key(a):return MOUSE,roles[MOUSE]['stock_sha256'],a
    def tally(d,k):count.setdefault(d,Counter())[k]+=1
    def entry(a,source,i,name,g,n,group,note,kind=None,promote=False,extra=None,extra_flags=()):
        k=key(a);d=source.split('/')[0];fs=sorted(set(flags(g,n))|set(extra_flags));was=by.get(k)
        if kind is None:kind=('bounded_entry_or_block'if n else was['scope_type']if was else'localized_entry_without_span')
        iv=[interval(a,n)]if n else []
        rec=dict(source_file=source,record_index=i,alias=name,original_evidence_grade=g,
             normalized_evidence=fs,subsystem=group,coverage_type=kind,selected_span_bytes=n,
             evidence_reference=d+'/REPORT.md',ordinary_outputs=note,
             unverified='Scoped ordinary evidence only; no full nontrivial implementation or actual physical timing inferred.')
        if extra:rec.update(extra)
        if was:
            e=was;prior=e['scope_type'];priorf=set(e['normalized_evidence'])
            e['source_records'].append(rec)
            e['scopes_reported_by_sources']=sorted(set(e['scopes_reported_by_sources']+[kind]),key=PRIORITY.index)
            e['scope_type']=e['scopes_reported_by_sources'][0]
            e['all_subsystem_labels']=sorted(set(e['all_subsystem_labels']+[group]))
            e['normalized_evidence']=sorted(priorf|set(fs));e['selected_source_intervals']=unique_intervals(e['selected_source_intervals']+iv)
            tally(d,'existing_entry_refs')
            if prior!=e['scope_type'] or priorf!=set(e['normalized_evidence']):
                upgrades.append(dict(address=hex(a),image_role=MOUSE,source=source,prior_scope=prior,new_scope=e['scope_type'],added_flags=sorted(set(e['normalized_evidence'])-priorf)))
        else:
            e=dict(image_role=MOUSE,stock_sha256=k[1],entry_address=hex(a),canonical_subsystem=group,
                all_subsystem_labels=[group],scope_type=kind,scopes_reported_by_sources=[kind],
                normalized_evidence=fs,complete_function=kind in ('complete_trivial_return','complete_trivial_getter'),
                source_records=[rec],selected_source_intervals=iv)
            by[k]=e;tally(d,'new_entry_addresses')
        if promote:
            assert not was
            p=anchor_by.pop(k)
            e['prior_nonentry_anchor']=p;e['selected_source_intervals']=unique_intervals(e['selected_source_intervals']+p['selected_source_intervals'])
            promoted.append(dict(image_role=MOUSE,address=hex(a),prior_anchor=p,new_entry_source=source,
                no_double_count_as_active_anchor=True,reason=note))
            tally(d,'promoted_prior_anchor')
        else:assert k not in anchor_by,('unresolved anchor overlap',d,hex(a))
    def anchor(a,source,i,name,g,n,kind,note,extra=None):
        k=key(a);d=source.split('/')[0];assert k not in by,('anchor is already independent',d,hex(a))
        iv=[interval(a,n)]if n else []
        rec=dict(source_file=source,record_index=i,label=name,grade=g,selected_span_bytes=n,
             selected_source_intervals=iv,scope_note=note,no_independent_entry_count=True)
        if extra:rec.update(extra)
        if k in anchor_by:
            p=anchor_by[k];p.setdefault('supplementary_ordinary_evidence',[]).append(rec)
            p['selected_source_intervals']=unique_intervals(p['selected_source_intervals']+iv)
            tally(d,'existing_anchor_refs')
        else:
            anchor_by[k]=dict(image_role=MOUSE,stock_sha256=k[1],address=hex(a),kind=kind,label=name,source_file=source,
                grade=g,scope_note=note,selected_source_intervals=iv,count_as_function=False,source_records=[rec])
            tally(d,'new_anchor_addresses')
    def span(r):
        a=addr(r['start']);n=int(r['end_exclusive'],16)-a
        assert r['stock_W134_equal'] and n>0
        sizekeys=[k for k in r if k.startswith('comparison_span_not_')]
        assert len(sizekeys)==1 and r[sizekeys[0]]==n
        return a,n
    d='STOCK-USER-STATUS-DETAIL';src=d+'/evidence.json';j=load(src)
    assert j['stock_W134_native_equal']
    for i,r in enumerate(j['static']['spans']):
        a,n=span(r);name=r['name']
        if a in (0xe06ffa8,0xe06ff90,0xe06ff10):
            entry(a,src,i,name,'N/B'if a!=0xe06ffa8 else'N',n,'configuration',
                  'Independently invoked normal enum lookup/positive time request helper; actual worker and physical rate unknown.')
        else:anchor(a,src,i,name,'N',n,'ordinary_configuration_internal_route_anchor',
              'Ordinary profile/DPI/rate internal route only; marker consumer and physical effect unknown.')
    d='STOCK-PROFILE-SAVE-DETAIL';src=d+'/evidence.json';j=load(src)
    assert j['stock_W134_native_equal'] and j['no_persistence_backend_execution_or_analysis']
    for i,r in enumerate(j['static']['spans']):
        a,n=span(r);name=r['name']
        if a in (0xe0737f4,0xe073588):
            entry(a,src,i,name,'N/B',n,'configuration','Original legal ordinary type8 request prefix/wrapper; global dirty and deferred request, physical persistence unknown.')
        else:anchor(a,src,i,name,'N',n,'ordinary_configuration_internal_route_anchor','Ordinary internal save/caller route; no full persistence or independent function claim.')
    c=j['static']['previously_scoped_shutdown_prefix'];a,b=map(addr,c['comparison_span']);assert key(a) in by and c['native_not_executed']
    entry(a,src,'prior_shutdown_prefix', 'known_ordinary_shutdown_static_control','S',b-a,'lifecycle',
        'Previously scoped ordinary shutdown prefix; no known direct save target in bounded static comparison; no execution or later callee claims.')
    d='STOCK-PROFILE-DEFAULT-DETAIL';src=d+'/evidence.json';j=load(src)
    assert j['stock_W134_equal_for_named_template_fields_and_replay'] and j['reset_never_executed']
    for i,r in enumerate(j['static']['spans']):
        a,n=span(r);name=r['name']
        if a==0xe0721e4:
            anchor(a,src,i,name,'S/B',n,'ordinary_configuration_internal_route_anchor','Historical ordinary template copy prefix only; reset/full copy not executed or reconstructed.')
        else:
            assert key(a) in by
            entry(a,src,i,name,'N/B'if a==0xe0708e8 else'N'if a==0xe06c108 else'S',n,by[key(a)]['canonical_subsystem'],
             'Prior known ordinary copy/getter or normal partial application; named default fields only, actual reset/physical apply unknown.')
    d='STOCK-ORDINARY-MODE-DETAIL';src=d+'/evidence.json';j=load(src)
    assert j['static_only'] and j['alternate_mode_execution_count']==0
    for i,r in enumerate(j['scoped_spans']):
        a,n=span(r);name=r['name']
        if a==0xe07181c:
            anchor(a,src,i,name,'S',n,'ordinary_configuration_internal_route_anchor','Known ordinary model GET inside route, not independent entry.')
        else:
            assert key(a) in by
            entry(a,src,i,name,'S',n,by[key(a)]['canonical_subsystem'],'Static known mode4 ordinary selection; no alternate mode operation or full source claim.')
    d='STOCK-WIRED-LIFECYCLE-DETAIL';src=d+'/evidence.json';j=load(src)
    assert j['native_stock_W134_equal'] and not j['actual_USBD_application_message_publish_and_registration_proven']
    for i,r in enumerate(j['static']['entries']):
        a=addr(r['address']);n=r['comparison_span_not_function_length'];assert r['stock_W134_equal']
        pr=r['status']=='prior_nonentry_anchor_promotion'
        kind='complete_trivial_return'if r['complete_one_instruction_return']else'external_boundary'if pr else 'bounded_entry_or_block'
        entry(a,src,i,r['label'],r['grade'],n,'usb'if a in (0xe0731a8,0xe08053c,0xe0825a4,0xe082582,0xe0824b4,0xe0825e6,0xe0733ac)else'lifecycle',
            r['meaning'],kind,promote=pr)
    q=j['static']['newly_identified_app_direct_followup_call_anchor']
    anchor(addr(q['address']),src,'app_direct_call', 'ordinary_known_wired_lifecycle_callsite','S',None,
        'ordinary_branch_or_callsite_anchor','Actual known direct ordinary caller, no independent entry or extra span.',dict(target=q['target']))
    d='STOCK-ORDINARY-USB-PROVENANCE';src=d+'/evidence.json';j=load(src)
    assert j['new_independent_entries']==1 and j['new_entry']['complete_trivial_getter']
    for i,r in enumerate(j['source_mapping']):
        a=addr(r['address']);new=r['new_independent_entry'];g='N+'if new else ''
        if new:assert a==addr(j['new_entry']['address']) and key(a)not in by
        else:assert key(a)in by,(hex(a),d)
        entry(a,src,i,r['sdk_symbol_candidate'],g,10 if new else None,'usb',r['observed_ordinary_scope'],
           'complete_trivial_getter' if new else by[key(a)]['scope_type'],
           extra=dict(public_sdk_source=r['source'],provenance_strength=r['provenance_strength'],exact_symbol_or_build_identity_proven=False),
           extra_flags=['public_source_role_correspondence'if r['provenance_strength']=='role_only' else'public_source_semantic_correspondence'])
    d='STOCK-ORDINARY-RTOS-PROVENANCE';src=d+'/evidence.json';j=load(src)
    assert j['native_stock_W134_equal'] and j['static']['queue_get_RAM_veneer_confirmed']
    rtnew={0xe0855fc,0xe08561a,0xe07d55c,0xe07d64c,0xe07d750,0xe08864a}
    for i,r in enumerate(j['static']['spans']):
        a,n=span(r);name=r['alias'];q=r['grade']
        assert (key(a)not in by)==(a in rtnew)
        entry(a,src,i,name,'N/S'if a in (0xe0855fc,0xe08561a,0xe07d55c,0xe07d64c,0xe07d750,0xe07db68)else'S',n,
          by[key(a)]['canonical_subsystem']if key(a)in by else'rtos', 'Existing normal RTOS or arithmetic semantics; exact source config/symbol identity and full complex implementation not proved.',
          extra=dict(public_sdk_source=r['source'],public_correspondence=r['public_correspondence'],provenance_strength=q,exact_symbol_or_build_identity_proven=False),
          extra_flags=['public_source_semantic_correspondence']if q!='arithmetic_only'else['ordinary_arithmetic_correspondence'])
    # Source report independently confirms the previously bounded ordinary registered API slots.
    # Promote these exact callable roots, with OLD declared comparison spans only.
    assert j['static']['known_normal_USB_enqueue_lock_unlock_API_slots_and_K_FOREVER_confirmed']
    for a,name in ((0xe083034,'ordinary_USB_registered_lock_callback'),(0xe083162,'ordinary_USB_registered_unlock_callback')):
        p=anchor_by[key(a)];assert p['kind']=='ordinary_lock_wrapper_bounded_anchor'
        assert len(p['selected_source_intervals'])==1
        start,end=conv(p['selected_source_intervals'][0]);assert start==a
        entry(a,src,'registered_API_slots',name,'N/S',end-start,'usb',
          'Confirmed ordinary controller registered independent callback slot; reuses prior AUX span without claiming whole function or new inspected bytes.',
          promote=True,extra=dict(prior_declared_span_reused=True))
    # A direct-call site / veneer does not imply a separately bounded implementation.
    # No individual span was declared for these metadata rows; preserve both stock-only and common anchors.
    for i,r in enumerate(j['static']['direct_caller_anchors']):
        a=addr(r['stock_caller']);k=key(a)
        kind='ordinary_call_veneer_anchor'if a in(0xe087d84,0xe087d66)else'ordinary_branch_or_callsite_anchor'
        assert k not in by
        anchor(a,src,i,'known ordinary callsite/veneer','S',None,kind,
            'Original stock ordinary callsite metadata only; no independent entry or additional comparison span.',
            dict(target=r['target'],stock_W134_same_anchor=r['W134_same_anchor']))
    anchor(0x23006880,src,'queue_get_RAM_veneer','ordinary_USB_consumer_queue_get_RAM_veneer','S',None,'ordinary_call_veneer_anchor',
          'Confirmed normal consumer veneer role; no independently declared code span or additional count.')
    # Do not split the 52 in-span distinctive instruction checks into separate entries or extra spans.
    assert not set(by)&set(anchor_by)
    entries=sorted(by.values(),key=lambda e:(e['image_role'],addr(e['entry_address'])))
    anchors=sorted(anchor_by.values(),key=lambda a:(a['image_role'],int(a['address'],16)))
    assert len(promoted)==3 and len(entries)==236
    for a in anchors:a['same_address_independent_catalogued']=False
    err=deepcopy(j['previous_role_erratum'])
    err.update(dict(source=src,old_files_unchanged=True,role_correction_only_not_new_entry=True,
         semantic_corrected_api='k_work_reschedule_for_queue(queue, delayable_work, timeout)',timeout_is_request_not_physical_latency=True))
    # Retain previous auxiliary ranges as comparison-only and all prior metadata, no binary reads.
    aux=old['preserved_v2_supplemental_references']['auxiliary_ordinary_USB']['refs']
    overview=[]
    for role in(MOUSE,RX,APP):
        items=[e for e in entries if e['image_role']==role]
        ivs=[conv(iv)for e in items for iv in e['selected_source_intervals']]
        extras=[conv(iv)for a in anchors if a['image_role']==role for iv in a['selected_source_intervals']]
        if role==MOUSE:extras.extend(conv(iv)for r in aux for iv in r['selected_source_intervals'])
        nbytes=roles[role]['known_original_defined_record_bytes'];stats=[]
        for group in sorted({e['canonical_subsystem']for e in items}):
            sub=[e for e in items if e['canonical_subsystem']==group];ss=[conv(iv)for e in sub for iv in e['selected_source_intervals']]
            stats.append(dict(subsystem=group,unique_entry_addresses=len(sub),scope_type_counts=dict(Counter(e['scope_type']for e in sub)),
             evidence_flag_counts=dict(Counter(f for e in sub for f in e['normalized_evidence'])),independent_catalogue_span_union_bytes=area(ss)if ss else None))
        overview.append(dict(image_role=role,stock_sha256=roles[role]['stock_sha256'],known_original_defined_record_bytes=nbytes,
            unique_entry_addresses=len(items),scope_type_counts=dict(Counter(e['scope_type']for e in items)),
            complete_trivial_return_count=sum(e['scope_type']=='complete_trivial_return'for e in items),
            complete_trivial_getter_count=sum(e['scope_type']=='complete_trivial_getter'for e in items),
            complete_nontrivial_functions_proven=0,evidence_flag_counts=dict(Counter(f for e in items for f in e['normalized_evidence'])),
            independent_catalogue_span_union_bytes=area(ivs)if ivs else None,
            including_declared_anchor_and_auxiliary_spans_union_bytes=area(ivs+extras)if ivs or extras else None,
            independent_catalogue_span_to_defined_image_bytes_reference_only=area(ivs)/nbytes if ivs else None,
            declared_nonentry_anchors=sum(a['image_role']==role for a in anchors),
            span_note='Defined bytes include code/data/tables. Finite declared comparison area; not a whole decompilation ratio.',
            subsystem_stats=stats))
    assert [x['unique_entry_addresses']for x in overview]==[176,60,0]
    assert sum(i['complete_trivial_return_count']for i in overview)==3 and sum(i['complete_trivial_getter_count']for i in overview)==1
    assert len(entries)==old['unique_entry_addresses']+sum(c['new_entry_addresses']for c in count.values())
    assert len(anchors)==old['active_nonentry_anchors']+sum(c['new_anchor_addresses']for c in count.values())-len(promoted)
    gaps=json.loads((HERE/'gaps.json').read_text('utf-8-sig'))
    for g in gaps:
        for p in g['local_evidence']:assert (R/p).is_file(),p
    definitions=deepcopy(old['coverage_type_definition']);definitions['complete_trivial_return']='Three proven ordinary one-instruction return callbacks; no subsystem completeness.'
    definitions['complete_trivial_getter']='One isolated complete three-instruction normal USB status accessor; no complex function completeness.'
    print(json.dumps(dict(schema_version=5,base_snapshot='STOCK-FUNCTION-MAP-MASTER-V4/master.json',source_pins=PINS,input_manifest_integrity=intact,
      source_deltas={d:dict(c)for d,c in count.items()},new_independent_mouse_entry_addresses=22,new_independent_receiver_entry_addresses=0,
      incremental_independent_entry_refs=sum(c['new_entry_addresses']+c['existing_entry_refs']for c in count.values()),
      reused_existing_entry_refs=sum(c['existing_entry_refs']for c in count.values()),
      unique_entry_addresses=len(entries),active_nonentry_anchors=len(anchors),
      incremental_new_nonentry_anchor_addresses=sum(c['new_anchor_addresses']for c in count.values()),
      existing_anchor_refs=sum(c['existing_anchor_refs']for c in count.values()),prior_anchor_promotions=promoted,scope_or_evidence_flag_upgrades=upgrades,
      USB_provenance_rows=21,RTOS_provenance_rows=19,RTOS_distinctive_instruction_checks_not_entries=52,
      RTOS_direct_caller_anchors=17,RTOS_stock_W134_changed_caller_anchors=2,known_call_veneers_not_counted_as_independent_entries=3,
      semantic_errata=[err],historical_reset_prefix_counted_only_as_anchor=True,
      complete_trivial_functions=4,complete_trivial_returns=3,complete_trivial_getters=1,complete_nontrivial_functions_proven=0,
      whole_firmware_function_count=None,whole_firmware_decompilation_percentage=None,
      total_known_defined_stock_image_bytes=sum(r['known_original_defined_record_bytes']for r in roles.values()),
      image_overview=overview,coverage_type_definition=definitions,unknown_images=old['unknown_images'],catalogue=entries,nonentry_anchors=anchors,gaps=gaps,
      source_reference_only=old['source_reference_only'],preserved_v2_supplemental_references=old['preserved_v2_supplemental_references'],
      notes='V4 and its earlier evidence preserved. All new provenance is semantic ordinary evidence, not recovered exact ELF symbols, exact build or complete complex functions.',
      no_firmware_read=True,no_device_io=True,no_firmware_output=True),indent=2,ensure_ascii=True))
if __name__=='__main__':main()
