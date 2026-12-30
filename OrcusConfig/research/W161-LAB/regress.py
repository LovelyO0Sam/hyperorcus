from pathlib import Path
import sys,subprocess,json,hashlib
here=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert __debug__ and sha(here/'W161.hex')=='9693e0e1dc724c8d52cca2e80825dadbe08dd493f7207acdbb527b2bf5649f46'
passed={}
for name in 'firmware evidence run window verify111 verify spi usb wired161 gap combined verify87 paired88 usb38 native_expiry factory_check'.split():
 log=here/(name+'.log')
 with log.open('wb') as out:
  subprocess.run([sys.executable,'-B',name+'.py'],cwd=here,stdout=out,stderr=subprocess.STDOUT,check=True)
 print('PASS',name,flush=True)
 passed[name]=sha(log)
 if name in ['usb','window','verify111','factory_check']:
  data=log.read_text('utf8')
  (here/(name+'.json')).write_text(json.dumps(json.loads(data[data.index('{'):]),indent=2))
assert (here/'mock.bin').read_bytes()==(here/'Factory/W161-mock.bin').read_bytes()
(here/'tests.json').write_text(json.dumps(dict(mouse=sha(here/'W161.hex'),offline=True,passed=passed),indent=2))
