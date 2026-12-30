"""Ordinary data identity and timer/SOF evidence gate.
Read only already-confirmed ordinary C roots, and only specific known call/field markers.
No unverified dispatch resolution, no hardware/security mechanism study, no new native/model
simulation, no external code execution, device access or firmware generation.
"""
from pathlib import Path
import json,hashlib,re
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];R=HERE.parent
PINS={
  "research/STOCK-FUNCTION-MAP-MASTER-V5/master.json": "e4666d75e168f876244e579c7b1bdc46ae3414a65d42f561887027f8a75c2da0",
  "research/DOT-POST-DEEPSEEK-QUALITY/quality.json": "408d7a0c5550f2642d6a38d15c83dc2c4e49280b248807a39fd5d72b8b2e67ff",
  "research/STOCK-SAMPLE-IDENTITY-DETAIL/evidence.json": "4be13ab4e28c48b4da27d6868165a8a792b53c65b00d137b1abc13d6b52185fd",
  "research/W157-LAB/evidence.json": "ddcdef3409b2abc800300866200434b5d1c6a1596db4a67a55488aa5fe8b363e",
  "research/W159-LAB/evidence.json": "06d56be5017ec93b626754ddcf7f65ed5a1ac2c2b173d40ab63f1e45bc4a0de4",
  "research/W160-LAB/evidence.json": "23557d3fc609ee0e07d7aacdd432f33e954b61503d17bfb9a8633008c87bdac6",
  "research/W152-LAB/evidence.json": "d4b56fadaedf3da7ddb3744c48e4f0a2dc7ced00aca9bf77b1b8c9a0df7b998b",
  "research/W154-LAB/evidence.json": "d0c8ea6d54eb942d65b032c15561269a6582c1fd9b492c4c4e407df529abf681",
  "research/STOCK-ORDINARY-RTOS-PROVENANCE/evidence.json": "d49d9ee7722c36eaab1cbd55b9fafe1f55a4333d511a97dc8dbabd214e47d236",
  "research/ARCH-WIRED-LAB/REPORT.md": "ff0876bb7c2a7a36cbec2c2d2ac5ce550c767c80c1e5885fc418c4a5fba12f25",
  "research/FLASH-MOTION-LAB/HARDWARE-CAPTURE-REPORT.md": "95b0184b324bbb4eebd8f7557949e352c5034d81dc5d4cd0d1cacfbcc1e79e96",
  "research/HY41-FRAME-LAB/hy41-evidence.json": "7c7280c62b6ec20600963986736565c91ef884b61df7a0862acfb04581d05e66",
  "research/W120-LAB/EXTERNAL-OPTICAL-TEST-PLAN.md": "973c73cc3944952eb119086df15297beeab15ddb81f8d824ffc4615ebe9bd4ac",
  "research/W121-LAB/example_report.json": "a9235cd44456acd5fd684930e7f692a0df5fb728e46caf94a5fa2dd851beb258",
  "research/W122-LAB/example_report.json": "b3763f171078a9f06f0f88c1f52cf91bed9b5b8c49b5aefaaad2dbfcb7b5c9f0",
  "research/W124-LAB/results.json": "f391712a64e50c265db205c3b2dc70820f850991aae56d7dba39226e5aeffc5b",
  "research/W123-LAB/README.md": "9c8da1c246a6a72ac9a8cf7f980196a75f47af4f7437b5dcaab90a310f32fd29",
  "research/DEEPSEEK-STOCK-LAB/whole-firmware/ghidra-output/mouse_cpurad/functions/0x0e07eee0.c": "487d909502d202c502b1d7cbe89ddada8280969be6f150e3c3e0f7d85c9f513a",
  "research/DEEPSEEK-STOCK-LAB/whole-firmware/ghidra-output/mouse_cpurad/functions/0x0e07ef64.c": "b377439b8d6c77cd3e1aae5c3bba2faddc9d9e01086c34e6961e19a7fff8447d",
  "research/DEEPSEEK-STOCK-LAB/whole-firmware/ghidra-output/mouse_cpurad/functions/0x0e072d64.c": "c2331c4f081a745181e3f19a23b1373bbb94600fdde92cafb53c6d3c595cbb48",
  "research/DEEPSEEK-STOCK-LAB/whole-firmware/ghidra-output/mouse_cpurad/functions/0x0e06d7a0.c": "9d6e38c503b32e11948e34624b9c2d020364953ffd6364f2c07da8896c73c8e7",
  "research/DEEPSEEK-STOCK-LAB/whole-firmware/ghidra-output/mouse_cpurad/functions/0x0e06dce8.c": "e446f6efc6785ab600ec63c37c872f052fda2207a96889972120d8c09fa13acc",
  "research/DEEPSEEK-STOCK-LAB/whole-firmware/ghidra-output/mouse_cpurad/functions/0x0e072a7c.c": "1623ac96a8b6931b48800438d5f0e4f0be97ea65682b99763df3ad4f0be5ceda",
  "research/DEEPSEEK-STOCK-LAB/whole-firmware/ghidra-output/mouse_cpurad/functions/0x0e080596.c": "f1863192d3ad3615ecad90554862349e792a982eb62bd322ad8035feceaf9d51",
  "research/DEEPSEEK-STOCK-LAB/whole-firmware/ghidra-output/mouse_cpurad/functions/0x0e0824a6.c": "f7b7465654856eda19c327c9ddb16a8489753783eaa65f85d9389be51b11c83d"
}
BASE=R/'DEEPSEEK-STOCK-LAB/whole-firmware'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_text('utf-8-sig'))
def main():
 for p,h in PINS.items():assert sha(ROOT/p)==h,p
 q=load(R/'DOT-POST-DEEPSEEK-QUALITY/quality.json')
 v=load(R/'STOCK-FUNCTION-MAP-MASTER-V5/master.json')
 rows={(x['role'],int(x['entry'],16)):x for x in q['known_V5_entry_mapping']}
 known={(x['image_role'],int(x['entry_address'],16)):x for x in v['catalogue']}
 assert q['resolved_known_V5_entries']==236 and set(rows)==set(known)
 # Only these already established normal ordinary functions. Do not open the
 # broader mixed USB IRQ auto-C at 0xe07835c; its index alone is not evidence.
 selection={
  0xe07eee0:('ordinary decoded producer',
    ['param_2 != 0','local_c = 0xff','thunk_FUN_0e08561a(uVar3);',
     'bVar1 >> 7','(*param_1 & 0xf) >> 3','*(undefined2 *)(param_1 + 2)','*(undefined2 *)(param_1 + 4)'],
    'Normal data extraction and marker enqueue; existing producer parameter3 has no proven independent frame/time semantics.'),
  0xe07ef64:('ordinary fixed-notification worker',
    ['FUN_0e07d494(uVar1,&uStack_14','(*(code *)*puVar2)(uVar3);'],
    'Known worker obtains software record then dispatches ordinary callback with existing data pointer; not an exposure record.'),
  0xe072d64:('ordinary six-byte motion callback',
    ['void FUN_0e072d64(char *param_1)','if (*param_1 !=','local_62 = *(short *)(param_1 + 2);',
     'local_60 = *(short *)(param_1 + 4);','if (param_1[1] =='],
    'Known normal callback uses two decoded statuses plus signed XY; aggregate native counter semantics verified in prior normal research.'),
  0xe06d7a0:('ordinary SPI completion notification',
    ['FUN_0e07d750('],
    'Only already established normal completion-to-sem notification call existence, not SPI hardware or any other instructions.'),
  0xe06dce8:('ordinary timer service sequence',
    ['FUN_0e072a7c();','FUN_0e0692dc();'],
    'Known normal motion selector precedes ordinary maintenance call as separately native-verified; no other timer logic analyzed.'),
  0xe072a7c:('ordinary configured motion selector',
    ['UNRECOVERED_JUMPTABLE','(*UNRECOVERED_JUMPTABLE)();'],
    'Auto-C ordinary dispatch body contains indirect-call modeling uncertainty. Do not infer an independent phase-control interface or extra argument semantics.'),
  0xe080596:('registered ordinary mouse software SOF no-op',
    ['void FUN_0e080596(void)','return;'],
    'Existing ordinary mouse SOF callback remains a return-only body; corroborates earlier actual normal class path.'),
  0xe0824a6:('ordinary SOF class wrapper',
    ['void FUN_0e0824a6(int param_1)','(*UNRECOVERED_JUMPTABLE)();'],
    'Previous ordinary ABI quality correction applies: generic callback device argument is lost in auto-C, not new hardware timing proof.')
 }
 out=[]
 for adr,(role,markers,scope) in selection.items():
  k='mouse_cpurad',adr;assert k in known
  x=rows[k];p=(BASE/x['code_file']).resolve()
  assert p.parent==(BASE/'ghidra-output/mouse_cpurad/functions').resolve()
  assert p.stat().st_size<8192
  # Only presence/order of the listed known ordinary text markers is checked.
  # Never emit whole function bodies or interpret unconfirmed branches/registers.
  text=p.read_text('utf-8-sig')
  hits=[m in text for m in markers];assert all(hits),(hex(adr),hits)
  if adr==0xe06dce8:assert text.index(markers[0])<text.index(markers[1])
  out.append(dict(address=hex(adr),ordinary_role=role,auto_C_sha256=sha(p),
   known_ordinary_markers_found=len(hits),auto_decompile_warning_lines=x['auto_warning_lines'],
   ordinary_scoped_observation=scope,source_kind='Ghidra stock C support + pinned earlier ordinary native evidence',
   new_frame_identity_proved=False,new_phase_actuator_proved=False,whole_C_semantics_proven=False))
 boundary=rows['mouse_cpurad',0xe07835c]
 # Earlier proven data/lifecycle and timing; no new virtual executions.
 sample=load(R/'STOCK-SAMPLE-IDENTITY-DETAIL/evidence.json')
 assert not sample['physical_exposure_or_SPI_launch_identity_proven']
 assert not sample['unique_acquisition_id_known_in_ordinary_callback_data']
 assert sample['no_callback_does_not_imply_physical_stall']
 assert sample['zero_xy_with_motion_valid_flag_zero_can_publish_existing_pending']
 alias=load(R/'W157-LAB/evidence.json')
 histories=alias['actual_W134_normal_pipeline_counterexamples']
 assert all(x['compared_known_FIFO_source_USB_ring_and_stable_and_completion_all_identical']for x in histories)
 assert all(x['physical_occurrence_or_latency_not_measured']for x in histories)
 cadence=load(R/'W159-LAB/evidence.json');assert cadence['virtual_IRQ_events_total']==288 and not cadence['physical_device_access']
 assert any('Keep original 115' in c for c in cadence['conclusions'])
 hy=load(R/'HY41-FRAME-LAB/hy41-evidence.json')['hardware_status']
 assert not any(hy[k]for k in ('sensorlock_verified','frame_sync_verified','orcus_hardware_verified','physical_latency_measured'))
 opt=load(R/'W121-LAB/example_report.json');assert not any(opt[k]for k in ('optical_phase_criteria_met','SensorLock_verified','ORCUS_hardware_verified','physical_latency_measured'))
 count=load(R/'W122-LAB/example_report.json');assert not any(count[k]for k in ('sensorlock_verified','optical_phase_verified','physical_latency_measured','frame_rate_measured','mechanism_identified','no_aliasing_proven'))
 contract=load(R/'W124-LAB/results.json');assert contract['model_only'] and not contract['actual_orcus_exposure_mapping_known'] and not contract['actual_orcus_actuator_known']
 result=dict(source_pins=PINS,auto_C_stock_identity=next(x for x in q['actual_original_HEX_hash_checks'] if x['image_role']=='mouse_cpurad')['actual_original_HEX_sha256'],
   previous_quality_scope_236_ordinary_starts_verified=True,scoped_auto_C_roots=out,
   mixed_USB_IRQ_not_opened=dict(address='0xe07835c',index_only=True,auto_body_bytes=boundary['auto_body_bytes'],
       actual_normal_SOF_marker_known_from_previous_W152=True),
   reviewed_existing_ordinary_evidence=dict(stock_W134_data_interface_kind='normal decoded status/XY callbacks, not optical frame records',
       ordinary_counterexamples_W157_groups=len(histories),ordinary_visible_histories_can_collapse=True,
       zero_callback_and_zeroXY_are_distinct=True,ordinary_source_pending_can_recover_on_real_zeroXY_data=True,
       physical_stall_not_identified=True,previous_W159_normal_IRQ_cadence_events=288,
       old_result_only_software_timing_not_physical_exposure=True),
   prior_qualification_evidence=dict(HY41_physical_verified=False,W120_external_observation_plan_only=True,
       W121_capture_kind=opt['capture_kind'],W121_optical_phase_criteria=False,
       W122_source_kind=count['source_kind'],W122_mechanism_identified=False,W124_model_only=True,
       W124_actual_ORCUS_exposure_mapping_known=False,W124_actual_ORCUS_actuator_known=False),
   hard_sync_evidence_gate=[
    dict(required='Independent identifiable actual exposure observations, including low/zero movement',status='UNPROVED',
       reason='Previously established PAW family motion/data ready behavior and actual decoded ordinary interface are not a calibrated optical frame clock.'),
    dict(required='Supported, measured sensor phase control and repeatable adjustment response',status='UNPROVED',
       reason='No new ordinary interface with this contract in reviewed roots; existing public references are different sensors/model evidence. No unknown low-level configuration examined.'),
    dict(required='Common-clock actual USB transaction and/or wireless report timing plus corresponding exposure',status='UNPROVED',
       reason='Known software SOF, SPI completion, queue and callback markers have different identities and delays. Static C is not physical feedback.'),
    dict(required='Independent stop/resume and missed-frame interpretation',status='UNPROVED',
       reason='No callback is not physical frame stop; zero XY with complete data is distinct, and old queued report ownership may persist.'),
    dict(required='Ordinary same-epoch immutable per-acquisition/report identity and verified terminal',status='UNPROVED',
       reason='Existing stock shared-latest notifications and even W134 preserved per-record XY are not independent exposure IDs. Known report ownership limitations remain.')],
   software_fallback_priority=[
       'Keep native proven normal 8K internal cadence 115 us and preserve ordinary maintenance/wheel/idle behavior.',
       'First establish real same-epoch accepted ordinary acquisition -> callback/worker-ready -> report acceptance -> confirmed delivery/terminal sequence, separately preserve losses, queue age and cancellation.',
       'Only evaluate independent software deadline/timestamp alignment when lawful ordinary acquisition schedule can be separated without changing maintenance/wheel cadence; no fabricated readiness, dropped reports, extra sampling or retries.',
       'Use real verified events/ordinary source ownership and measured timing distributions; keep ordinary stable fallback without blocking on phase. Existing W159/W160 reference models are not new implementation.'],
   new_hardware_per_frame_source_proved=False,new_supported_sensor_phase_actuator_proved=False,
   hard_sensorlock_or_framesync_verified=False,actual_physical_latency_measured=False,
   no_new_model_or_native_replay=True,new_original_function_claimed=0,no_unknown_dispatch_following=True,
   unknown_or_protected_code_analyzed=False,real_device_access=False,firmware_generated=False,DeepSeek_scripts_executed=False)
 print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':main()
