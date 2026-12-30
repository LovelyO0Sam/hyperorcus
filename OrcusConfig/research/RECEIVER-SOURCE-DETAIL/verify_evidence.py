from pathlib import Path
from hashlib import sha256
import json, subprocess, sys
ROOT=Path(__file__).resolve().parent
E=json.loads((ROOT/'native-evidence.json').read_text(encoding='utf-8'))
S=json.loads((ROOT/'supplement.json').read_text(encoding='utf-8'))
result=json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'source_detail_native.py')],cwd=ROOT,encoding='utf-8'))
assert E==result, 'native evidence differs'
assert E['model_only'] and E['physical_tested'] is False
assert E['stock_sha256']==S['stock_sha256']
assert S['exact_R38_clear_image_verified'] is False and S['firmware_generated'] is False
assert len(S['entries'])==13 and len({x['entry'] for x in S['entries']})==13
assert all(x['grade'] in ('N','S','B') and x['unknown'] for x in S['entries'])
assert E['direct_source']['same_order_after_source_reuse'] and E['direct_source']['source_fifo_empty']
assert E['generic_wrapper']['wrapper_freed_on_pop'] and E['generic_wrapper']['payload_released_separately']
assert E['empty_wait']['timeout_words']==['0xffffffff','0xffffffff']
assert E['coalesced_notice']['repeat_coalesces'] and E['coalesced_notice']['consumer_or_latch_rearm_not_proven']
names=set()
for line in (ROOT/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
    expected,name=line.split('  ',1)
    assert name not in names and name in ('README.md','supplement.json','source_detail_native.py','native-evidence.json','verify_evidence.py')
    assert sha256((ROOT/name).read_bytes()).hexdigest()==expected, name
    names.add(name)
assert len(names)==5
print('4 bounded native groups reproduced; 13 map entries; 5 hashes verified')
