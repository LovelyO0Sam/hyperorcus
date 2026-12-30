from pathlib import Path
import hashlib, json, shutil, subprocess, sys, tempfile
import regression
lab=Path(__file__).resolve().parent
release=lab.parents[1]/'release'
dest=release/'W223-R43-1.10-OFFLINE'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(folder):
 for line in (folder/'SHA256SUMS.txt').read_text('utf-8-sig').splitlines():
  assert sha(folder/line[66:])==line[:64],line
def run(*args):
 subprocess.run(args,cwd=lab,check=True,timeout=180)
def save(p,data):p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
def main():
 if not __debug__:raise RuntimeError('assertions required')
 regression.run()
 run('C:/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe','/nologo','/target:winexe','/platform:x64','/optimize+','/out:HostTiming.exe','HostTiming.cs')
 run(str(lab/'HostTiming.exe'),'--test')
 run(sys.executable,'-s','-m','PyInstaller','--onefile','--windowed','--noconfirm','--name','Orcus223','--add-binary','HostTiming.exe;.','panel211.py')
 panel=lab/'dist/Orcus223.exe'
 run(str(panel),'--smoke')
 run(sys.executable,'-s','-m','PyInstaller','--onefile','--windowed','--noconfirm','--name','OrcusUpdate','updater.py')
 prior=release/'ORCUS-W206-R39-RECOVERY-VERIFIED'
 verify(prior)
 with tempfile.TemporaryDirectory(dir=lab) as t:
  out=Path(t)/'out'
  def put(p,rel,digest=None):
   if digest:assert sha(p)==digest,p
   dst=out/rel;dst.parent.mkdir(parents=True,exist_ok=True)
   shutil.copy2(p,dst);assert sha(p)==sha(dst)
  put(lab/'W223.hex','Mouse/W223-CPURAD.hex')
  put(lab/'rx/R43.hex','Receiver/R43-CPURAD.hex',json.loads((lab/'rx/pair.json').read_text())['sha256'])
  put(lab.parent/'DEEPSEEK-STOCK-LAB/v1.10/inputs/receiver_cpuapp.hex','Receiver/CPUAPP-1.10.hex','d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1')
  put(panel,'Panel/Orcus223.exe')
  put(lab/'dist/OrcusUpdate.exe','OrcusUpdate.exe')
  for name in ['README.md','LIVE-TEST-PROTOCOL.md']:put(lab/name,name)
  for name in ['deadline','replay','layout','test210','loop','extra','coupled','copy8','copy8_heap','early-publish','fast0-wrap','rx/usb41','rx/native-expiry','rx/pair']:
   p=lab/(name+'.json');put(p,'Evidence/'+p.name)
  for _,suite in regression.suites:
   for name in suite.split():put(lab/'logs'/(name+'.log'),'Evidence/logs/'+name+'.log')
  shutil.copytree(lab/'baseline',out/'Baseline')
  shutil.copytree(prior,out/'Recovery/History');verify(out/'Recovery/History')
  p=release/'W134-FIFO-WIRED/ORCUS-H20-W134-FIFO-MOUSE.exe'
  put(p,'Recovery/W134/'+p.name,'351544a2c213d2b4c9c719a487008cd76f7058fc6d5c37f4e5b39008b3fac745')
  for digest in ['a0a1d69f7ed81afe9b389ae91c44cdfa1cc9dc9d8e65c81fcecd75ce8e31818f','5d4f40cf70d5bce7d9b16dcfc8b3dd87eeea207fe75429e8b606b29047a5df1f']:
   p,=[p for p in Path('D:/Orcus/1.10').glob('*.exe') if sha(p)==digest]
   put(p,'Recovery/OEM-1.10/'+p.name,digest)
  run(str(out/'OrcusUpdate.exe'),'--verify')
  def files():return {p.relative_to(out).as_posix():sha(p) for p in sorted(out.rglob('*')) if p.is_file()}
  save(out/'manifest.json',dict(stock='1.10',mouse='W223',receiver='R43',schema='0x0225',
   physical_tested=False,automatic_flash=False,community_updater_in_this_bundle=False,community_updater_directory='release/W223-R43-1.10-CUSTOM-UPDATER',
   exposure_lock_verified=False,wireless_phase_loop_verified=False,usb_rate_verified=False,
   updater_mode="OEM 1.10 only, offline W223/R43 verification",panel_smoke=True,host_summary_tests=5,regression_scripts=[n for _,s in regression.suites for n in s.split()],
   sha256=files()))
  (out/'SHA256SUMS.txt').write_text(''.join(f'{v}  {k}\n' for k,v in files().items()),encoding='utf8')
  verify(out)
  if dest.exists():
   verify(dest)
   assert {p.relative_to(dest) for p in dest.rglob('*') if p.is_file()}=={p.relative_to(out) for p in out.rglob('*') if p.is_file()}
  shutil.copytree(out,dest,dirs_exist_ok=True)
  verify(dest)
  run(str(dest/'Panel/Orcus223.exe'),'--smoke')
  run(str(dest/'OrcusUpdate.exe'),'--verify')
  print('Verified',dest)
if __name__=='__main__':main()

