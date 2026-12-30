from pathlib import Path
import sys,subprocess,json,hashlib
here=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert __debug__ and sha(here/'W164.hex')=='b76aa37b7784e21c6caee6d2533e305a25daec6f9d5fe8d77842d547daa4cf7c'
passed={}
for name in 'firmware evidence atk_replay stall retry overflow run window verify111 verify spi usb wired164 gap combined verify87 paired88 usb38 native_expiry factory_check'.split():
 log=here/(name+'.log')
 with log.open('wb') as out:
  subprocess.run([sys.executable,'-B',name+'.py'],cwd=here,stdout=out,stderr=subprocess.STDOUT,check=True)
 print('PASS',name,flush=True)
 passed[name]=sha(log)
 if name in ['usb','window','verify111','factory_check']:
  data=log.read_text('utf8')
  (here/(name+'.json')).write_text(json.dumps(json.loads(data[data.index('{'):]),indent=2))
for test in ['atk_stop','frame_shadow','stress']:
 with (here/(test+'.log')).open('wb') as out:
  subprocess.run([sys.executable,'-B',test+'.py'],cwd=here,stdout=out,stderr=subprocess.STDOUT,check=True)
assert (here/'mock.bin').read_bytes()==(here/'Factory/W164-mock.bin').read_bytes()
(here/'tests.json').write_text(json.dumps(dict(mouse=sha(here/'W164.hex'),offline=True,passed=passed),indent=2))
