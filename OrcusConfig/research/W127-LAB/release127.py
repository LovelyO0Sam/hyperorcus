"""Folder-only packaging. No device access."""
from firmware import *
from pair import P,SEVEN
import hashlib,subprocess
def digest(blob):return hashlib.sha256(blob).hexdigest()
def load(p):return json.loads(p.read_text('utf-8-sig'))
def files(d,names):return {n:(d/n).read_bytes() for n in names.split()}
def sums(data):return ''.join(digest(blob)+'  '+name+'\n' for name,blob in sorted(data.items())).encode()
def publish(folder,data):
 dst=ROOT/'release'/folder
 assert not dst.exists()
 dst.mkdir()
 for name,blob in dict(data,**{'SHA256SUMS.txt':sums(data)}).items():
  assert Path(name).name==name
  (dst/name).write_bytes(blob)
 assert sums({p.name:p.read_bytes()for p in dst.iterdir()if p.name!='SHA256SUMS.txt'})==(dst/'SHA256SUMS.txt').read_bytes()
 print(folder,len(data))
def main():
 assert __debug__ and SCHEMA==0x127
 r=load(LAB/'regression.json');diag=load(LAB/'diag.json');spi=load(LAB/'spi-regression.json')
 h='2cdb7c5491bc9d338e6f2b104dc23b9740a6603f993b9c7a4e6bb1d3053c03ff'
 assert h==r['sha256']==sha(LAB/'W127-OFFLINE.hex')==spi['candidate_hex_sha256']
 assert r['copies']==1024 and r['motion_savings']=={'0':1440,'31':864} and sum(r['all_producers'].values())==1475
 assert r['cancel']==dict(cases=48,reacquired_after_valid=48,stale_callbacks=0) and r['ordinary']==512
 assert diag['recovery']==112 and diag['stock_spi_traces']==96 and diag['diagnostic_mmio_writes']==0
 assert spi['cases']==320 and spi['ordinary_6B']['cs_to_start_both']==67
 assert 'Ran 124 tests' in (LAB/'unittest.log').read_text() and (LAB/'unittest.log').read_text().strip().endswith('OK')
 assert subprocess.check_output([LAB/'Read127.exe','test'],cwd=LAB).startswith(b'PASS')
 prior=ROOT/'release/W118-HOTPATH-QUEUE-WIRED'
 prev='ORCUS-H20-W118-HOTPATH-QUEUE-MOUSE.exe'
 assert sha(prior/prev)=='1a93348149a7f7fdccd90d849e2e4bd24f0a62a678ba30611302de1d29c1b78a'
 assert sums({p.name:p.read_bytes()for p in prior.iterdir()if p.name!='SHA256SUMS.txt'})==(prior/'SHA256SUMS.txt').read_bytes()
 config=LAB.parent/'W128-LAB';check=LAB.parent/'W129-LAB'
 assert load(config/'native-differential.json')['images_sha256']['W127']==h
 assert (config/'selftest.log').read_text('utf-8-sig').startswith('PASS 206')
 subprocess.run([check/'OrcusCheck129.exe','--test'],check=True)
 with tempfile.TemporaryDirectory(dir=LAB)as td:
  tmp=Path(td);fact=T.IMAGES['mouse']
  file=tmp/fact.filename;b,im=build();b.write(file)
  assert sha(file)==h and Image(file).mem==im.mem
  rep=dict(hardware_tested=False,receiver_changed=False,sensorlock=False,schema='0x0127',artifacts={'mouse':dict(file=file.name,sha256=h)})
  spec=dict(P.PACKAGES['mouse'],name='ORCUS-H20-W127-QUEUE16-MOUSE.exe',title='ORCUS-H20-W127 QUEUE16 WIRED')
  original,=[x for x in (ROOT/'bin/stock').glob('*.exe') if sha(x)==spec['stock_sha256']]
  rep['mouse']=P._package(original,P._sfx_prefix(original.read_bytes()),spec,tmp,rep,SEVEN,tmp)
  pkg=(tmp/spec['name']).read_bytes();assert digest(pkg)==rep['mouse']['sha256']
  pub=files(LAB,'README.md TIMING.md Read127.exe Protocol.cs WiredGetTransport.cs Read127.cs mock.bin detail.bin samples.bin host.log firmware.py regression.py native.py timing.py spi.py checks64.py route_check.py verify111.py release127.py regression.json spi-regression.json diag.json timing.json route.json unittest.log')
  pub.update({spec['name']:pkg,'W127-RELEASE.hex':file.read_bytes(),'manifest.json':json.dumps(rep,indent=2).encode()})
  back=files(prior,prev+' Read118.exe mock.bin detail.bin samples.bin')
  back.update({'STOCK-mouse.exe':original.read_bytes(),'RECOVERY.md':b'ORCUS H20 37B0:0042 mouse only. W118 verified wired rollback, Read118.exe status checks schema 0x0118. STOCK-mouse.exe is the manufacturer fallback. Check hashes and power first. Do not unplug or use on receiver.'})
  publish('W127-RECOVERY',back)
  publish('W127-QUEUE16-WIRED',pub)
  publish('W128-FACTORY-WIRED',files(config,'README.md FactoryProtocol.cs FactoryTests.cs FactoryForm.cs WiredFactoryTransport.cs build.ps1 OrcusFactory128.exe selftest.log native-differential.json W112-mock.bin W118-mock.bin W127-mock.bin offline-preview.png'))
  publish('W129-INPUT-CHECK',files(check,'README.md Check129.cs Recovery.cs Protocol.cs WiredGetTransport.cs build.ps1 OrcusCheck129.exe'))
  print(rep)
if __name__=='__main__':main()
