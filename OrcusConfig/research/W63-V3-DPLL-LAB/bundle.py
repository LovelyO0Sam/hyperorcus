"""Assemble a flat Studio bundle from verified release outputs. No updater execution."""
from pathlib import Path
import json,hashlib,zipfile

HERE=Path(__file__).resolve().parent
release=HERE.parents[1]/'release'
def sha(data):return hashlib.sha256(data).hexdigest()

def checked(path):
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
  files={n:z.read(n) for n in z.namelist()}
 sums=files.pop('SHA256SUMS.txt').decode().splitlines()
 assert {line[66:]:line[:64] for line in sums}=={k:sha(v) for k,v in files.items()}
 return files

def bundle():
 if not __debug__:raise RuntimeError('assertions required')
 files=checked(release/'W63-R27-V3-DPLL-LAB.zip')
 back=checked(release/'W63-R27-RECOVERY.zip')
 old=checked(release/'W62-R27-MOTION-SNAPSHOT-LAB.zip')
 manifest=json.loads(files.pop('manifest.json'))
 assert manifest['files']=={k:sha(v) for k,v in files.items()}
 for role in ('mouse','receiver'):
  spec=manifest[role]
  assert sha(back['STOCK-'+role+'.exe'])==spec['original_sha256']
  assert sha(files[spec['file']])==spec['sha256']
 for k in ('receiver_cpurad','receiver_cpuapp'):
  assert manifest['artifacts'][k]==json.loads(old['manifest.json'])['artifacts'][k]
 for k in ('ORCUS-H20-W62-MOUSE-ONLY.exe','CRYSTAL-8K-R27-RECEIVER-ONLY.exe','W62-Control.exe'):
  assert back[k]==old[k]
 gui=release/'ORCUS-CTRL-STUDIO-W63-V4.40'
 for name in ('OrcusCtrlStudioW63.exe','test-results.txt'):files[name]=(gui/name).read_bytes()
 for name in ('fork_audit.json','optical_audit.py'):
  files[name]=(HERE/name).read_bytes()
 assert not json.loads(files['fork_audit.json'])['third_apb_fork_supported_by_sdk']
 assert not json.loads(files['feedback.json'])['hardware_enabled']
 assert json.loads(files['offline.json'])['w63_cooldown']['synthetic_native_sequences']==16
 assert files['V3-PORT.md']==(HERE/'V3-PORT.md').read_bytes()
 for name in ('QY-UPSTREAM-FRAMESYNC.md','SENSOR-EVIDENCE-SUMMARY.md','TAIL-QUEUE.md','compare_w62.json','unittest.log','edge_epoch.json','panel_wire.log'):files[name]=(HERE/name).read_bytes()
 assert 'Panel checks 170' in files['test-results.txt'].decode('utf-16' if files['test-results.txt'].startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig') and b'Ran 124 tests' in files['unittest.log'] and files['unittest.log'].strip().endswith(b'OK')
 assert json.loads(files['compare_w62.json'])['frames']==192
 assert b'PASS 135 native Thumb' in files['panel_wire.log']
 assert json.loads(files['edge_epoch.json'])['second_allocation_races']==256
 manifest['files']={k:sha(v) for k,v in files.items()}
 files['manifest.json']=json.dumps(manifest,indent=2).encode()
 files['SHA256SUMS.txt']=''.join(sha(v)+'  '+k+'\n' for k,v in sorted(files.items())).encode()
 target=release/'W63-R27-V3-DPLL-STUDIO.zip'
 with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED) as z:
  for k,v in sorted(files.items()):z.writestr(k,v)
 assert checked(target)=={k:v for k,v in files.items() if k!='SHA256SUMS.txt'}
 panel=release/'ORCUS-CTRL-STUDIO-W63-V4.40.zip'
 components={k:files[k] for k in ('OrcusCtrlStudioW63.exe','test-results.txt','README.md','V3-PORT.md')}
 with zipfile.ZipFile(panel,'x',zipfile.ZIP_DEFLATED) as z:
  for k,v in components.items():z.writestr(k,v)
  z.writestr('SHA256SUMS.txt',''.join(sha(v)+'  '+k+'\n' for k,v in sorted(components.items())))
 assert checked(panel)==components
 with (release/'W63-R27-SHA256SUMS.txt').open('x') as sums:
  for p in (target,panel,release/'W63-R27-RECOVERY.zip',release/'W63-R27-V3-DPLL-LAB.zip'):
   digest=sha(p.read_bytes());print(p.name,digest);sums.write(digest+'  '+p.name+'\n')
if __name__=='__main__':bundle()
