from pathlib import Path
import sys,subprocess,json,hashlib
here=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert __debug__ and sha(here/'W162.hex')=='6389312be25b4f99630ba695103215291d47a53e1b4ad11f80ac2b1bd08cc40a'
passed={}
for name in 'firmware evidence overflow run window verify111 verify spi usb wired162 gap combined verify87 paired88 usb38 native_expiry factory_check'.split():
 log=here/(name+'.log')
 with log.open('wb') as out:
  subprocess.run([sys.executable,'-B',name+'.py'],cwd=here,stdout=out,stderr=subprocess.STDOUT,check=True)
 print('PASS',name,flush=True)
 passed[name]=sha(log)
 if name in ['usb','window','verify111','factory_check']:
  data=log.read_text('utf8')
  (here/(name+'.json')).write_text(json.dumps(json.loads(data[data.index('{'):]),indent=2))
assert (here/'mock.bin').read_bytes()==(here/'Factory/W162-mock.bin').read_bytes()
(here/'tests.json').write_text(json.dumps(dict(mouse=sha(here/'W162.hex'),offline=True,passed=passed),indent=2))
