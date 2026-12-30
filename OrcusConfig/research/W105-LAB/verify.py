"""Offline verification entry point. No I/O with the device."""
import json,hashlib,subprocess,sys
from pathlib import Path
here=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('requires assertions')
wired=here.parent/'W64-WIRED'
sources=json.loads((wired/'results.json').read_text())['real']['files']
assert set(sources)=={p.name for p in wired.glob('2026*.csv')}
for name,(n,h) in sources.items():
 p=wired/name
 assert hashlib.sha256(p.read_bytes()).hexdigest()==h
 assert len(p.read_text().splitlines())==n+1
summary={}
for name in ['resources','calibration','recovery','burst','chain','cs','contract']:
 proc=subprocess.run([sys.executable,'-B',name+'.py'],cwd=here,capture_output=True)
 if proc.returncode:raise RuntimeError(proc.stderr.decode(errors='replace'))
 data=json.loads(proc.stdout)
 dest=here/(name+'.json')
 dest.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
 summary[name]=hashlib.sha256(dest.read_bytes()).hexdigest()
 print(name,'OK',flush=True)
print(json.dumps(dict(sha256=summary,physical_test=False,hardware_sync_verified=False),indent=2))
