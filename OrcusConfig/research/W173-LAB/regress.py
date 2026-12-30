from pathlib import Path
import sys,subprocess,json,hashlib
here=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert __debug__ and sha(here/'W166.hex')=='00b48f2f89a674981a69e14df5c07de019056c7f63186cbfba19133e81cc7026'
passed={}
for name in 'firmware evidence atk_replay stall retry telemetry overflow run window verify111 verify spi usb wired166 gap combined verify87 paired88 usb38 native_expiry factory_check'.split():
 log=here/(name+'.log')
 with log.open('wb') as out:
  subprocess.run([sys.executable,'-B',name+'.py'],cwd=here,stdout=out,stderr=subprocess.STDOUT,check=True)
 print('PASS',name,flush=True)
 passed[name]=sha(log)
 if name in ['usb','window','verify111','factory_check']:
  data=log.read_text('utf8')
  (here/(name+'.json')).write_text(json.dumps(json.loads(data[data.index('{'):]),indent=2))
for test in ['atk_stop','frame_shadow','timer131','atk_routes','atk_channel','conditions','disappeared','stress']:
 with (here/(test+'.log')).open('wb') as out:
  subprocess.run([sys.executable,'-B',test+'.py'],cwd=here,stdout=out,stderr=subprocess.STDOUT,check=True)
 passed[test]=sha(here/(test+'.log'))
 print('PASS',test,flush=True)
assert (here/'mock.bin').read_bytes()==(here/'Factory/W166-mock.bin').read_bytes()
(here/'tests.json').write_text(json.dumps(dict(mouse=sha(here/'W166.hex'),offline=True,passed=passed),indent=2))
