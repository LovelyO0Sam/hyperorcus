from pathlib import Path
import json,subprocess,sys
from hashlib import sha256
HERE=Path(__file__).resolve().parent
def rerun(script):
 return json.loads(subprocess.check_output([sys.executable,'-B',str(HERE/script)],cwd=HERE,encoding='utf-8'))
def read(name):
 return json.loads((HERE/name).read_text(encoding='utf-8-sig'))
scope=read('scope-evidence.json');native=read('native-evidence.json')
assert scope==rerun('verify_scope.py')
assert native==rerun('ordinary_buffer_native.py')
assert scope['selected_span_count']==26 and scope['total_nonoverlapping_selected_bytes']==1466
assert scope['distinctive_instruction_anchors']==34
assert len(scope['new_small_independently_localized_entries'])==5
assert native['native_groups']==1 and native['external_flag']==1
assert native['stock_sha256']==scope['stock_sha256'] and native['model_only']
assert native['descriptor_enqueued_count']==native['descriptor_released_count']==1
assert native['view_data_pointer_same_as_app_stable'] and native['ordinary_completion_callback_same_stable_pointer']
assert native['allocation_requests_data_size']==0 and native['view_length']==native['view_capacity']==8
assert not native['physical_tested'] and scope['receiver_exact_sdk_self_report_verified'] is False
names=set()
for line in (HERE/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
 expected,name=line.split('  ',1)
 assert name not in names and '/' not in name and '\\' not in name
 assert sha256((HERE/name).read_bytes()).hexdigest()==expected,name
 names.add(name)
assert names=={'README.md','mapping.json','scope-evidence.json','native-evidence.json','ordinary_buffer_native.py','verify_scope.py','verify_evidence.py'}
print('26 independently selected spans (1466 bytes), 34 anchored instructions, one new native ordinary group, seven SHA checks all reproduced; physical_tested=false')
