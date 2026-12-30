from pathlib import Path
import sys,subprocess,json,hashlib
here=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert __debug__ and sha(here/'W165.hex')=='9a2212617e7b2d352d21ea7e6c2f8dc8a52f7b4acb1de92ae9fcda0a27d911ee'
passed={}
for name in 'firmware evidence atk_replay stall retry telemetry overflow run window verify111 verify spi usb wired165 gap combined verify87 paired88 usb38 native_expiry factory_check'.split():
 log=here/(name+'.log')
 with log.open('wb') as out:
  subprocess.run([sys.executable,'-B',name+'.py'],cwd=here,stdout=out,stderr=subprocess.STDOUT,check=True)
 print('PASS',name,flush=True)
 passed[name]=sha(log)
 if name in ['usb','window','verify111','factory_check']:
  data=log.read_text('utf8')
  (here/(name+'.json')).write_text(json.dumps(json.loads(data[data.index('{'):]),indent=2))
for test in ['atk_stop','frame_shadow','timer131','atk_routes','stress']:
 with (here/(test+'.log')).open('wb') as out:
  subprocess.run([sys.executable,'-B',test+'.py'],cwd=here,stdout=out,stderr=subprocess.STDOUT,check=True)
assert (here/'mock.bin').read_bytes()==(here/'Factory/W165-mock.bin').read_bytes()
(here/'tests.json').write_text(json.dumps(dict(mouse=sha(here/'W165.hex'),offline=True,passed=passed),indent=2))
