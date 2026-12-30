from pathlib import Path
import json,sys,subprocess
from hashlib import sha256
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];R=ROOT/'research'
G=R/'DEEPSEEK-STOCK-LAB/whole-firmware/ghidra-output/receiver_cpurad/functions'
sys.path.insert(0,str(ROOT/'bin/source'))
from superlamzu.hexfile import Image
F=ROOT/'bin/source/firmware/ORCUS/receiver/DM198_8K_Dongle_54H20_capurad_code_v0.0.1.9_20261018.hex'
def h(p):return sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
S=read(HERE/'scope.json');assert h(F)==S['stock_sha256']
im=Image(F);cs=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
anchors=(
(0xe0bf664,'ldr','r0, [r0, #0x10]'),
(0xe0bf66a,'ldr','r3, [r3, #0x20]'),
(0xe0bf66e,'bx','r3'),
(0xe0b5d6a,'ldrh','r3, [r5, #0x12]'),
(0xe0b5d70,'ldrh','r2, [r5, #0x10]'),
(0xe0b5d7c,'bl','#0xe0bb67c'),
(0xe0b5dc6,'strh','r3, [r5, #0x12]'),
(0xe0b5dd0,'ldrb','r3, [r5, #0x14]'),
(0xe0b5dd4,'ldr','r4, [r5, #0x20]'),
(0xe0b5dd6,'adds','r3, #0x1b'),
(0xe0b5cc0,'ldrb','r3, [r0, #9]'),
(0xe0b5ce6,'b.w','#0xe0c216a'),
(0xe0b5e4e,'subs','r3, #1'),
(0xe0b5e6c,'bl','#0xe0b5cb4'),
(0xe0bfe0e,'bl','#0xe0b5e40'),
)
for a,m,o in anchors:
 i=next(cs.disasm(im.get(a,4),a,1));assert (i.mnemonic,i.op_str)==(m,o),(hex(a),i.mnemonic,i.op_str)
assert im.u32(0xe0c62f8)==0xe0bf665
pins=[G/(x+'.c') for x in ['0x0e0b5d44','0x0e0b5cb4','0x0e0bf664','0x23001d5c']]+[
 R/'STOCK-FUNCTION-MAP-RECEIVER/rate_lifecycle_native.py',
 R/'STOCK-FUNCTION-MAP-RECEIVER/native-evidence.json',
 R/'DOT-POST-DEEPSEEK-RECEIVER/native-evidence.json',
 R/'RECEIVER-BUFFER-LIFETIME-DETAIL/native-evidence.json',
 R/'RECEIVER-RATE-MAP/native-evidence.json',
 R/'RECEIVER-SOURCE-DETAIL/native-evidence.json',
 R/'ARCH-RF-LAB/README.md',
 R/'W81-R31-FAST-DIAG-LAB/wireless-batch.csv'
]
meta=dict(stock_sha256=h(F),static_instruction_anchors=[dict(address=hex(a),mnemonic=m,operands=o) for a,m,o in anchors],known_class_sof_table_slot_verified=True,pinned_inputs={p.relative_to(ROOT).as_posix():h(p)for p in pins},physical_tested=False)
if '--static-only' in sys.argv:
 print(json.dumps(meta,indent=2));raise SystemExit(0)
assert meta==read(HERE/'static-evidence.json')
E=read(HERE/'native-evidence.json')
assert E==json.loads(subprocess.check_output([sys.executable,'-B',str(HERE/'software_sync_native.py')],cwd=HERE,encoding='utf-8'))
assert E['native_groups']==2 and not E['physical_tested'] and E['model_only']
C,W=E['completion_chain'],E['sof_credit']
assert C['initial_capacity']==256 and C['actual_allocation_calls']==C['actual_unref_calls']==2
assert C['immediate_successor_accepted_before_old_unref'] and C['distinct_ordinary_source_fifo_and_descriptor_pool_free_objects'] and C['final_recycled_descriptor_count']==2
assert W['virtual_sof_callbacks']==5 and W['divider_credit_while_idle']==[1,2,2,2] and W['new_submission_callback_index']==5 and W['post_success_credit']==0
assert not S['independent_retry_ready_proven'] and not S['actual_sensor_exposure_lock_proven']
assert len(anchors)==15 and len(S['entries'])==7
names=set()
for line in (HERE/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
 expected,name=line.split('  ',1);assert name not in names and '/' not in name and '\\' not in name
 assert h(HERE/name)==expected,name;names.add(name)
assert names=={'README.md','scope.json','static-evidence.json','native-evidence.json','software_sync_native.py','verify_evidence.py'}
print('2 new ordinary native groups; 7 function roles; 15 instruction anchors and one SOF table slot; 6 hashes verified; no physical timing')
