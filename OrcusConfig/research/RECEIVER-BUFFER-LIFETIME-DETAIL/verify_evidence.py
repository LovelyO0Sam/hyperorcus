from pathlib import Path
import sys,json,subprocess
from hashlib import sha256
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
R=ROOT/'research';G=R/'DEEPSEEK-STOCK-LAB/whole-firmware/ghidra-output/receiver_cpurad/functions'
sys.path.insert(0,str(ROOT/'bin/source'))
from superlamzu.hexfile import Image
F=ROOT/'bin/source/firmware/ORCUS/receiver/DM198_8K_Dongle_54H20_capurad_code_v0.0.1.9_20261018.hex'
def h(p):return sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
S=read(HERE/'scope.json')
assert h(F)==S['stock_sha256']
im=Image(F);cs=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
checks=(
(0xe0be988,'bl','#0xe0bef9a'),
(0xe0be98e,'bl','#0xe0bfe9a'),
(0xe0be996,'mov','r5, r0'),
(0xe0be998,'bfc','r3, #1, #1'),
(0xe0be9a6,'mov','r0, r5'),
(0xe0beffa,'bl','#0xe0bf36c'),
(0xe0bf000,'mov','r5, r0'),
(0xe0bf00e,'strb.w','r3, [r4, #0x3c]'),
(0xe0bf020,'ldr','r3, [r3, #0x24]'),
(0xe0bf3b6,'bl','#0xe0bf4dc'),
(0xe0bf4e4,'bl','#0xe0bfc7e'),
(0xe0bf4f0,'bl','#0xe0bf488'),
(0xe0bf4f8,'bl','#0xe0bfdba'),
(0xe0bf500,'bl','#0xe0bc150'),
(0xe0bfddc,'cbz','r4, #0xe0bfde6'),
(0xe0bfde2,'blx','r3'),
(0xe0bcfea,'bl','#0xe0b351c'),
(0xe0bcff6,'strb.w','r4, [r0, #0x5a]'),
(0xe0bcffe,'strb.w','r3, [r0, #0x58]'),
(0xe0bd002,'pop','{r4, pc}'),
)
for a,mn,op in checks:
 i=next(cs.disasm(im.get(a,4),a,1))
 assert (i.mnemonic,i.op_str)==(mn,op),(hex(a),i.mnemonic,i.op_str)
pinned=[G/(entry+'.c') for entry in ['0x0e0be974','0x0e0bef9a','0x0e0bf36c','0x0e0bf4dc','0x0e0bef40','0x0e0bef68','0x0e0bf488','0x0e0bfdba','0x0e0bcfe6']]
pinned += [
 R/'DOT-POST-DEEPSEEK-RECEIVER/native-evidence.json',
 R/'DOT-POST-DEEPSEEK-RECEIVER/scope-evidence.json',
 R/'RECEIVER-LIFECYCLE-DETAIL/native-evidence.json',
 R/'STOCK-FUNCTION-MAP-RECEIVER/rate_lifecycle_native.py',
 R/'STOCK-FUNCTION-MAP-RECEIVER/native-evidence.json',
 R/'RECEIVER-VERSION-CHECK/retry-evidence.json',
]
meta=dict(stock_sha256=h(F),ordinary_instruction_anchors=[dict(address=hex(a),mnemonic=m,operands=o) for a,m,o in checks],
   confirmed_normal_interfaces=len(S['functions']),new_native_groups=2,pinned_inputs={p.relative_to(ROOT).as_posix():h(p) for p in pinned},physical_tested=False)
if '--static-only' in sys.argv:
 print(json.dumps(meta,indent=2));raise SystemExit(0)
assert meta==read(HERE/'static-evidence.json')
E=read(HERE/'native-evidence.json')
result=json.loads(subprocess.check_output([sys.executable,'-B',str(HERE/'lifetime_native.py')],cwd=HERE,encoding='utf-8'))
assert result==E and E['native_groups']==2 and E['model_only'] and not E['physical_tested']
assert len(S['functions'])==13 and len(checks)==20
normal,failure=E['normal'],E['generic_dequeue_failure']
assert normal['actual_inner_config_set_return']==normal['actual_outer_disable_return']==0
assert failure['actual_inner_config_set_return']==-5 and failure['actual_outer_disable_return']==0
assert 'scheduler_yield_boundary' in normal['events'] and 'scheduler_yield_boundary' not in failure['events']
for row in (normal,failure):
 for key in ('ordinary_class_ready_false','software_config_zero','software_enabled_false','ep_active_bitmap_zero','ordinary_ring_unchanged','app_busy_still_one','descriptor_release_not_observed','ordinary_completion_not_observed','borrowed_pointer_and_bytes_unchanged'):
  assert row[key],key
assert not S['ownership']['actual_udc_driver_release_or_cancel_chain_proven'] and not S['ownership']['independent_ready_retry_wake_proven']
names=set()
for line in (HERE/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
 expected,name=line.split('  ',1)
 assert name not in names and '/' not in name and '\\' not in name
 assert h(HERE/name)==expected,name
 names.add(name)
assert names=={'README.md','scope.json','native-evidence.json','static-evidence.json','lifetime_native.py','verify_evidence.py'}
print('2 native ordinary teardown groups; 13 normal interface rows; 20 anchored instructions; six file hashes verified; physical_tested=false')
