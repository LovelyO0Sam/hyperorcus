"""Restricted metadata and acknowledged ordinary HID ABI quality audit.
Input HEX are only hash-checked, never read as code. Unknown function rows supply
counts only; only a handful of previously proven ordinary HID C outputs are read.
No DeepSeek code execution, full C/disassembly reading, firmware/device operations.
"""
from pathlib import Path
from collections import Counter
import csv,json,hashlib
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];R=HERE.parent;DS=R/'DEEPSEEK-STOCK-LAB';WF=DS/'whole-firmware'
PINS={
  "research/STOCK-FUNCTION-MAP-MASTER-V5/master.json": "e4666d75e168f876244e579c7b1bdc46ae3414a65d42f561887027f8a75c2da0",
  "research/STOCK-IMAGE-COVERAGE/inventory.json": "a8532396d552c6dea0e688b392abec5b0a70194d27c66403f260c5a0a65f4911",
  "research/STOCK-ORDINARY-USB-PROVENANCE/evidence.json": "9a61444926a2451a814b98729293992f647cd53c4663d281d88988ef7fb2dbd6",
  "research/STOCK-ORDINARY-USB-PROVENANCE/REPORT.md": "2959002b3cf01b3597350c6ba633baea26a51e896fd011018432ae746c2d0bf1",
  "research/W152-LAB/evidence.json": "d4b56fadaedf3da7ddb3744c48e4f0a2dc7ced00aca9bf77b1b8c9a0df7b998b",
  "research/W154-LAB/evidence.json": "d0c8ea6d54eb942d65b032c15561269a6582c1fd9b492c4c4e407df529abf681",
  "phase_usb_submit_lifecycle.py": "a5b959c83bf6f7e8e752ff02fb6c0d4c8ff1fcc6f1364936378f9775e426f554",
  "phase_usb_submit_copy_candidate.py": "87dfe0c0c33032ab0e1361bb30a0dd48243c7c8b481e0d24135ce3b2db9f2b72",
  "research/DEEPSEEK-STOCK-LAB/README.md": "d7bc6c627a7a60138150caebba1ae2fa9fc24ba24b92b72fe34fc2197793197e",
  "research/DEEPSEEK-STOCK-LAB/evidence/summary.json": "ee59be9271d23080207d26369ef1b67e118fe7ceac49fd8b49e4e4e45f429a53",
  "research/DEEPSEEK-STOCK-LAB/evidence/v5-span-audit.json": "b3f73ea0b2eadcc2a6555ec7c78aceab1c1822b76fb41a6323dfabaf8f99af7b",
  "research/DEEPSEEK-STOCK-LAB/whole-firmware/README.md": "015fb8a02f13d50034b6585757e3f5e4e1b0554ef0733ee788c343784cfce852",
  "research/DEEPSEEK-STOCK-LAB/whole-firmware/evidence/whole-summary.json": "f7fcbdc5cacbd33e0c56cc0644341debf295d8b97643b428490341dc5a615733",
  "research/DEEPSEEK-STOCK-LAB/whole-firmware/evidence/input-provenance.json": "5d808517d27394e4454e9f3c44213466aca36f754690d252f82ac812be86d7df",
  "research/DEEPSEEK-STOCK-LAB/whole-firmware/evidence/known-entry-coverage.json": "2d27962bc1c20c81065c3d8e9ce54e902421ae5d7d753a2684a365c355dbbc7a",
  "research/DEEPSEEK-STOCK-LAB/whole-firmware/evidence/decompiler-warnings.json": "42b4c10feae3b51950725f2baa61a425af600739e6c6edd81713db5cbfa18e3f",
  "research/DEEPSEEK-STOCK-LAB/whole-firmware/ALL-FUNCTIONS.tsv": "dd44c5923892742a3cefd92617633f1a8dfeeb8f3af1f5a97be528a5006c75c0"
}
def sha(p):
 with p.open('rb')as f:
  return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_text('utf-8-sig'))
def a(x):return int(x,16)
def regions(x):
 return [(a(q.split('-')[0]),a(q.split('-')[1]))for q in x.split(';')if q]
def mapped(x):
 for s,d,n in ((0x0e08a570,0x23001c58,0x4d88),(0x0e08f2f8,0x230069e0,0x2b98)):
  if d<=x<d+n:return s+x-d
 return x
SDK='https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/'
H=SDK+'include/zephyr/usb/class/usbd_hid.h'
def main():
 for p,h in PINS.items():assert sha(ROOT/p)==h,p
 v5=load(R/'STOCK-FUNCTION-MAP-MASTER-V5/master.json')
 prior=load(R/'STOCK-IMAGE-COVERAGE/inventory.json')
 ds=load(WF/'evidence/whole-summary.json');dp=load(WF/'evidence/input-provenance.json')
 kc=load(WF/'evidence/known-entry-coverage.json');warn=load(WF/'evidence/decompiler-warnings.json')
 first=load(DS/'evidence/summary.json');spanrows=load(DS/'evidence/v5-span-audit.json')
 old={i['role']:i for i in prior['images']}
 declared={i['sha256']:i for i in dp['target_manifest']['registered_images']}
 assert len(old)==len(declared)==3 and len(v5['catalogue'])==236
 scope=[]
 for role,im in ds['images'].items():
  original=old[role];h=im['hex_sha256'];p=ROOT/original['path']
  assert p.is_file()and sha(p)==h==original['sha256']
  assert declared[h]['path']==original['path'] and declared[h]['defined_bytes']==original['defined_record_bytes']==im['defined_bytes']
  assert im['raw_span_bytes']==original['address_span_bytes']
  # Count file metadata only, never read unknown outputs.
  files=list((WF/'ghidra-output'/role/'functions').glob('*.c'))
  assert len(files)==im['decompiled_c_files']==im['functions']
  actual_total=sum(x.stat().st_size for x in files)
  # Reported size may be normalized text length, not literal on-disk byte count.
  # Compare file metadata only; never read unknown C to determine the cause.
  raw=im['raw_block']
  scope.append(dict(image_role=role,actual_original_HEX_sha256=h,
   original_file_size=p.stat().st_size,old_inventory_and_DS_metadata_agree=True,
   defined_bytes=im['defined_bytes'],raw_span_bytes=im['raw_span_bytes'],
   actual_output_filename_count=len(files),actual_output_file_size_total=actual_total,
   reported_decompiled_c_size=im['decompiled_c_bytes'],size_delta_actual_minus_reported=actual_total-im['decompiled_c_bytes'],
   size_accounting_definition_proven=False,
   raw_instruction_boundary_bytes_reported=raw['instruction_bytes'],
   raw_instruction_area_to_defined_bytes=raw['instruction_bytes']/im['defined_bytes'],
   copy_counterpart_function_pairs_reported=im['copy_counterpart_function_pairs'],
   functions_reported=im['functions'],warning_files_reported=im['warning_files'],
   warning_lines_reported=im['warning_lines'],thunks_reported=im['thunks'],
   physical_or_complete_decompile_claim=False))
 # Stream the public index. Non-V5 rows are counted by role/status only;
 # names, addresses, body ranges, aliases and C contents outside V5 not used.
 known={(e['image_role'],a(e['entry_address'])):e for e in v5['catalogue']}
 found={};overall=Counter();byrole={}
 with(WF/'ALL-FUNCTIONS.tsv').open('r',encoding='utf-8-sig',newline='')as f:
  for row in csv.DictReader(f,delimiter='\t'):
   role=row['image_role'];overall['rows']+=1
   stats=byrole.setdefault(role,Counter());stats['rows']+=1
   for c,hit in (('success',row['decompile_ok']=='true'),('thunks',row['thunk']=='true'),('warning_files',int(row['warning_lines'])>0)):
    overall[c]+=int(hit);stats[c]+=int(hit)
   overall['warning_lines']+=int(row['warning_lines']);stats['warning_lines']+=int(row['warning_lines'])
   k=role,a(row['entry'])
   if k not in known:continue
   assert k not in found
   rr=regions(row['body_ranges']);assert sum(hi-lo for lo,hi in rr)==int(row['body_bytes']) and any(lo<=k[1]<hi for lo,hi in rr)
   assert row['decompile_ok']=='true'
   file=(WF/row['code_file']).resolve();assert file.is_file() and file.parent==(WF/'ghidra-output'/role/'functions').resolve()
   found[k]=dict(role=role,entry=hex(k[1]),v5_scope=known[k]['scope_type'],
      auto_decompile_ok=True,auto_body_bytes=int(row['body_bytes']),auto_body_ranges=row['body_ranges'],
      auto_warning_lines=int(row['warning_lines']),auto_thunk=row['thunk']=='true',
      code_file=row['code_file'],entry_in_recorded_body=True,body_range_sum_consistent=True,
      mapped_not_semantically_verified=True)
 assert set(found)==set(known)
 for role,x in byrole.items():
  im=ds['images'][role]
  assert x['rows']==im['functions'] and x['success']==im['decompiled_functions']
  assert x['thunks']==im['thunks'] and x['warning_files']==im['warning_files'] and x['warning_lines']==im['warning_lines']
 assert overall['rows']==overall['success']==ds['totals']['functions']==3231
 assert overall['warning_files']==warn['totals']['warning_files']==587 and overall['warning_lines']==1177
 assert kc==ds['known_entry_coverage'] and kc['v5_entries_covered_as_function_starts']==len(found)
 assert first['master_v5']['master_json_sha256']==PINS['research/STOCK-FUNCTION-MAP-MASTER-V5/master.json']
 # V5 declared finite comparison intervals; seven narrow-accounting differences
 # reported by DeepSeek are not original full-function claims.
 exceptions=[]
 for q in spanrows:
  k=q['image_role'],a(q['entry']);e=known[k];g=found[k]
  orig=q['v5_interval'];x,y=map(a,(orig['begin'],orig['end_exclusive']))
  mx=mapped(x);my=mx+y-x
  assert any(a(iv['begin'])==mx and a(iv['end_exclusive'])==my for iv in e['selected_source_intervals'])
  fp=q['recovered_footprint'];assert y-a(fp['end_exclusive'])==q['excess_bytes']>0
  for neighbor in q['later_catalogue_entries_inside_v5_interval']:
   assert (k[0],a(neighbor['address'])) in known
  exceptions.append(dict(role=k[0],entry=hex(k[1]),v5_declared_comparison_span_matches_prior=True,
   v5_interval=orig,first_pass_recovered_footprint=fp,comparison_span_excess_bytes=q['excess_bytes'],
   later_known_ordinary_entries_inside=q['later_catalogue_entries_inside_v5_interval'],
   auto_body_bytes=g['auto_body_bytes'],auto_body_ranges=g['auto_body_ranges'],
   auto_warning_lines=g['auto_warning_lines'],different_metrics_not_complete_function_proof=True))
 assert len(exceptions)==7 and sum(x['comparison_span_excess_bytes']for x in exceptions)==104
 # Read only specifically named already-proven ordinary HID wrappers and positive control.
 code={};selected_line_endings=[]
 for loc in (0xe0816f2,0xe0824a6,0xe082718,0xe08271e,0xe082684,0xe0824ec):
  rec=found['mouse_cpurad',loc]
  f=WF/rec['code_file'];assert f.stat().st_size<8192
  raw_bytes=f.read_bytes();decoded=f.read_text('utf-8-sig')
  code[loc]=(decoded,sha(f))
  selected_line_endings.append(dict(address=hex(loc),disk_bytes=len(raw_bytes),normalized_utf8_bytes=len(decoded.encode('utf-8')),
      CRLF_count=raw_bytes.count(b'\r\n'),disk_minus_normalized=len(raw_bytes)-len(decoded.encode('utf-8'))))
 def text(x):return code[x][0]
 assert 'void FUN_0e08271e(int param_1)'in text(0xe08271e)and ')();'in text(0xe08271e)
 assert 'void FUN_0e082718(int param_1)'in text(0xe082718)and ')();'in text(0xe082718)
 assert '(*UNRECOVERED_JUMPTABLE)();'in text(0xe0824a6) and found['mouse_cpurad',0xe0824a6]['auto_warning_lines']==2
 assert '& 7) >> 2' in text(0xe0816f2)
 assert 'int FUN_0e082684(int param_1,undefined4 param_2,undefined4 param_3)'in text(0xe082684)
 assert '(*pcVar5)(iVar6,*(undefined4 *)(param_2 + 0x14));'in text(0xe0824ec)
 p=load(R/'STOCK-ORDINARY-USB-PROVENANCE/evidence.json')
 assert p['native_observations_equal']['registration'][0]['after_registration_FS_HS']==[91,91]
 assert p['native_observations_equal']['registration'][1]['after_registration_FS_HS']==[163,163]
 assert [x['submit_return']for x in p['native_observations_equal']['submit']]==[0,-1]
 # High-level types only, from earlier reviewed public SDK headers and scoped native
 # behavior. Auto-C output is not modified or turned into device/deployable code.
 corrections=[
 dict(address='0xe08271e',correction_type='ordinary_API_trampoline_signature_and_prior_name_erratum',
  auto_signature='void, one parameter, indirect call with no arguments',body_bytes=12,correct_semantics='Public HID registration dispatch: accepts device, report-descriptor pointer, descriptor size and user operations; forwards all four and returns ordinary integer result.',
  public_symbol_candidate='hid_device_register dispatch wrapper (not internal hid_dev_register implementation)',
  public_reference=H+'#L172-L185',native_reference='STOCK-ORDINARY-USB-PROVENANCE/evidence.json: actual normal 4-argument registration returns 0; lengths 91/163. Prior phase_usb_submit_lifecycle.py reset registers known callbacks.',internal_target_address_known=False,
  auto_c_sha256=code[0xe08271e][1],preserve_old_auto_C=True),
 dict(address='0xe082718',correction_type='ordinary_API_trampoline_signature',
  auto_signature='void, one parameter, indirect call with no arguments',body_bytes=6,
  correct_semantics='Public ordinary HID submit dispatch: device, report length, report buffer; ordinary integer success or error result returned.',
  public_symbol_candidate='hid_device_submit_report dispatch wrapper',public_reference=H+'#L186-L201',
  native_reference='Existing phase_usb_submit_copy_candidate.py normal submit boundary receives size=8 and stable buffer; W154 actual ordinary submit/completion route and submit implementation e082684 return status.',
  auto_c_sha256=code[0xe082718][1],preserve_old_auto_C=True),
 dict(address='0xe0824a6',correction_type='ordinary_registered_callback_argument',
  auto_signature='void class wrapper, auto indirect callback shown with no arguments',body_bytes=14,
  correct_semantics='Ordinary class SOF wrapper passes the registered HID device instance to optional SOF callback. Missing callback simply returns. Ordinary application callback remains no-op; no physical timing inferred.',
  public_symbol_candidate='usbd_hid_sof',public_reference=H+'#L164-L170',
  implementation_reference=SDK+'subsys/usb/device_next/class/usbd_hid.c#L398-L407',
  native_reference='W152 native ordinary SOF class callback provenance; real known mouse callback invoked with its actual device argument.',auto_c_sha256=code[0xe0824a6][1],preserve_old_auto_C=True)]
 controls=[
 dict(address='0xe0816f2',ordinary_semantics='Actual getter bit2 confirmed earlier, auto-C expression equivalent in known ordinary scope.',
   auto_c_sha256=code[0xe0816f2][1],no_full_application_claim=True),
 dict(address='0xe082684',ordinary_semantics='Auto-C internal ordinary submit has three arguments and integer result; candidate matches known normal ABI and previous native result, not all lower branches.',
   auto_c_sha256=code[0xe082684][1],no_full_application_claim=True),
 dict(address='0xe0824ec',ordinary_semantics='Known normal IN completion callback shown device+buffer; no transfer result in ordinary app callback. Prior W154/native and public source independently establish this limitation; other branches not certified.',
   auto_c_sha256=code[0xe0824ec][1],no_full_application_claim=True)]
 # The project cannot reclaim a whole-program percentage from raw instructions;
 # copied mapped code and thunks may represent the same semantics.
 raw=sum(x['raw_instruction_boundary_bytes_reported']for x in scope);defined=sum(x['defined_bytes']for x in scope)
 result=dict(scope='Metadata-only all-image accounting + explicitly recognized ordinary HID ABI sample checks.',
  source_pins=PINS,actual_original_HEX_hash_checks=scope,
  claimed_installer_inventory_only_crossreferenced=True,installer_or_archive_contents_read=False,
  not_available_mouse_cpuapp_or_exact_published_R38=True,
  all_function_metadata_totals=dict(overall),all_role_metadata_counts={r:dict(c)for r,c in byrole.items()},
  reported_instruction_diagnostics=dict(total_instruction_bytes=ds['totals']['instruction_bytes'],
    raw_instruction_bytes=raw,raw_instruction_area_div_defined=raw/defined,
    beyond_raw_mapped_instruction_bytes=ds['totals']['instruction_bytes']-raw,defined_bytes=defined,
    raw_to_copy_pairs=sum(x['copy_counterpart_function_pairs_reported']for x in scope),
    warning_categories_counts=warn['totals']['warning_categories'],unresolved_code_reference_metric=ds['totals']['unresolved_code_references'],
    total_decompilation_percent=None,full_program_semantic_correctness_proven=False),
  resolved_known_V5_entries=len(found),known_V5_auto_success_count=len(found),
  known_V5_warning_files=sum(x['auto_warning_lines']>0 for x in found.values()),
  known_V5_warning_lines=sum(x['auto_warning_lines']for x in found.values()),
  known_V5_thunks=sum(x['auto_thunk']for x in found.values()),
  first_pass_reported_CFG_roots_closed=first['counts']['cfg_closed_bodies'],
  helper_candidates_reported=kc['helper_candidates'],candidate_entries_listed_as_covered_reported=kc['helper_candidates_covered_as_function_starts'],
  helper_candidates_independent_semantic_verification=False,entrypoint_or_C_exists_is_not_correct_original_source=True,
  v5_span_accounting_exceptions=exceptions,known_V5_entry_mapping=sorted(found.values(),key=lambda x:(x['role'],a(x['entry']))),
  ordinary_HID_ABI_correction_overlay=corrections,ordinary_HID_positive_limited_controls=controls,
  selected_already_known_ordinary_C_line_ending_metadata=selected_line_endings,
  new_original_function_entries_claimed=0,full_complex_original_source_recovered=False,
  unknown_function_C_read=False,protected_content_analyzed=False,device_access=False,firmware_output=False,
  DeepSeek_scripts_executed=False)
 print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':main()
