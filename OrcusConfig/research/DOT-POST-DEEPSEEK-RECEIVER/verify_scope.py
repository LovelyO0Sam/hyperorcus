from pathlib import Path
from hashlib import sha256
import json,sys
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent
R=ROOT/'research'
D=R/'DEEPSEEK-STOCK-LAB/whole-firmware'
G=D/'ghidra-output/receiver_cpurad/functions'
S=R/'STOCK-FUNCTION-MAP-RECEIVER'
sys.path.insert(0,str(ROOT/'bin/source'))
from superlamzu.hexfile import Image
F=ROOT/'bin/source/firmware/ORCUS/receiver/DM198_8K_Dongle_54H20_capurad_code_v0.0.1.9_20261018.hex'
def hashfile(p):return sha256(p.read_bytes()).hexdigest()
def read_json(p):return json.loads(p.read_text(encoding='utf-8-sig'))
M=read_json(HERE/'mapping.json')
assert hashfile(F)==M['stock_sha256']
im=Image(F); stock_base=0xe0b1000
rawfile=D/'inputs/receiver_cpurad.bin'
assert im.base==stock_base
assert rawfile.stat().st_size==im.end-im.base
provenance=read_json(D/'evidence/input-provenance.json')
registered=[i for i in provenance['target_manifest']['registered_images'] if i['manifest_key']=='receiver_cpurad']
assert len(registered)==1 and registered[0]['sha256']==M['stock_sha256'] and registered[0]['path']==F.relative_to(ROOT).as_posix()
# Address-limited comparison against original HEX; no whole-image discovery.
cs=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
spans=[]
with rawfile.open('rb') as f:
 for row in M['rows']:
  a,b=int(row['start'],16),int(row['end_exclusive'],16)
  assert stock_base<=a<b<=im.end and b-a==row['comparison_span_bytes']
  f.seek(a-stock_base);r=f.read(b-a);s=im.get(a,b-a)
  assert len(r)==b-a and r==s, row['entry']
  instructions=list(cs.disasm(s,a))
  assert instructions and sum(i.size for i in instructions)==b-a, row['entry']
  spans.append(dict(entry=row['entry'],start=row['start'],end_exclusive=row['end_exclusive'],bytes=b-a,sha256=sha256(s).hexdigest(),deepseek_raw_equal=True,ordinary_selected_span_only=True,instruction_count=len(instructions)))
ranges=sorted((int(x['start'],16),int(x['end_exclusive'],16)) for x in spans)
assert all(ranges[i-1][1]<=ranges[i][0] for i in range(1,len(ranges)))
# Actual instruction anchors distinguish ordinary public semantics and avoid
# over-interpreting automatically recovered C parameter lists and atomics.
def inst(a):
 i=next(cs.disasm(im.get(a,4),a,1));return i.mnemonic,i.op_str
checks=(
 (0xe0bb6a6,'bl','#0xe0c212c'),
 (0xe0bb6cc,'bl','#0xe0bbf00'),
 (0xe0c213c,'bl','#0xe0c27ea'),
 (0xe0c2160,'bl','#0xe0c205c'),
 (0xe0c27e4,'str','r4, [r0], #4'),
 (0xe0c27ee,'ldr','r0, [r0, #-0x4]'),
 (0xe0bf88c,'bl','#0xe0be668'),
 (0xe0be674,'bl','#0xe0b5d44'),
 (0xe0be682,'bl','#0xe0be6f0'),
 (0xe0be688,'strb','r3, [r4, #9]'),
 (0xe0be6f2,'str','r1, [r0, #8]'),
 (0xe0be6f4,'str','r1, [r0]'),
 (0xe0be6f6,'strh','r2, [r0, #6]'),
 (0xe0be6f8,'strh','r2, [r0, #4]'),
 (0xe0be6fa,'bx','lr'),
 (0xe0bf724,'ldr','r1, [r4, #0x14]'),
 (0xe0bf732,'b.w','#0xe0bf5b4'),
 (0xe0bf594,'str.w','r5, [r4, #0x1a]'),
 (0xe0bf636,'str','r6, [r5, #0x1c]'),
 (0xe0bf65c,'b.w','#0xe0b6f8c'),
 (0xe0b6f2c,'b.w','#0xe0bbb54'),
 (0xe0b6f56,'b.w','#0xe0bbaec'),
 (0xe0b6f74,'ldr','r3, [r0, #0x1c]'),
 (0xe0b6fe0,'bl','#0xe0bbaec'),
 (0xe0bbb58,'b.w','#0xe0bbaf8'),
 (0xe0bbaf0,'b.w','#0xe0bba98'),
 (0xe0bbaae,'tst.w','r1, #0x1e'),
 (0xe0bbb12,'bl','#0xe0c21b4'),
 (0xe0c21b6,'movs','r1, #3'),
 (0xe0bbb3e,'str','r3, [r4, #0x28]'),
 (0xe0b2718,'ldaex','r2, [r3]'),
 (0xe0b2720,'stlex','r1, r0, [r3]'),
 (0xe0b272a,'b.w','#0xe0b26f4'),
 (0xe0b2700,'b.w','#0xe0bbaf8'),
)
for a,mn,arg in checks:
 actual=inst(a);assert actual==(mn,arg),(hex(a),actual)
kids=['0x0e0bb67c','0x0e0bbaf8','0x0e0bbaec','0x0e0bbb54','0x0e0c21b4','0x0e0be668','0x0e0be6f0','0x0e0bf842','0x0e0bf6aa','0x0e0bf584','0x0e0bf5b4','0x0e0b270c','0x0e0b26f4']
pinned=[G/(x+'.c') for x in kids]+[
 D/'evidence/input-provenance.json', R/'STOCK-ORDINARY-RTOS-PROVENANCE/REPORT.md',
 R/'STOCK-ORDINARY-USB-PROVENANCE/REPORT.md',
 S/'native-evidence.json',S/'rate_lifecycle_native.py',
 R/'RECEIVER-SOURCE-DETAIL/native-evidence.json',
 R/'RECEIVER-LIFECYCLE-DETAIL/native-evidence.json',
 R/'RECEIVER-RATE-MAP/native-evidence.json',
 R/'RECEIVER-VERSION-CHECK/retry-evidence.json',
 R/'STOCK-FUNCTION-MAP-MASTER-V5/master.json',
]
v5=read_json(R/'STOCK-FUNCTION-MAP-MASTER-V5/master.json')
known={int(x['entry_address'],16) for x in v5['catalogue'] if x['image_role']=='receiver_cpurad'}
for x in M['new_entry_coverage']:assert int(x['entry'],16) not in known
result=dict(stock_sha256=hashfile(F),deepseek_raw_sha256=hashfile(rawfile),deepseek_target_manifest_identity_consistent=True,
  reference_sdk_commit=M['reference_sdk_commit'],receiver_exact_sdk_self_report_verified=False,
  physical_tested=False,selected_span_count=len(spans),total_nonoverlapping_selected_bytes=sum(x['bytes'] for x in spans),
  spans=spans,distinctive_instruction_anchors=len(checks),new_small_independently_localized_entries=M['new_entry_coverage'],
  pinned_input_hashes={p.relative_to(ROOT).as_posix():hashfile(p) for p in pinned},
  whole_firmware_scan_or_coverage_percentage=False)
print(json.dumps(result,indent=2))
