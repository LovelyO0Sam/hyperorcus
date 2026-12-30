from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parent
suites=[('rx','test41 native_expiry usb41'),('.','firmware test_clock test210 test_smooth test_compare test_loop test_extra test_diag test_early_publish test_fast0_wrap test_copy8 test_copy8_heap test_host test_wireless_ref coupled audit214 deadline replay215 test_updater')]
def run():
 logs=root/'logs';logs.mkdir(exist_ok=True)
 for d,names in suites:
  for name in names.split():
   r=subprocess.run([sys.executable,'-B',name+'.py'],cwd=root/d,capture_output=True,timeout=240)
   (logs/(name+'.log')).write_bytes(r.stdout+r.stderr)
   print(name,r.returncode,flush=True)
   if r.returncode:print(r.stderr[-800:]);raise SystemExit(1)
if __name__=='__main__':run()
