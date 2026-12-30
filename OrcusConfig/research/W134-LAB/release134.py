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
 assert __debug__ and SCHEMA==0x134
 r=load(LAB/'regression.json');diag=load(LAB/'diag.json');spi=load(LAB/'spi-regression.json')
 h='345e7f4c8359bb689df257109a282a0c5b4edbb2323d905c3e79ef5aeb606620'
 assert h==r['sha']==sha(LAB/'W134-OFFLINE.hex')==spi['candidate_hex_sha256']
 assert r['savings']=={'0':100,'1':100,'-1':1200,'33':1200}
 assert r['producer']==2304 and r['radio']==8 and r['wired']==32
 m=load(LAB/'motion.json')
 assert m['late']==192 and m['ordinary']==576 and m['wake']==64 and len(m['nested'])==6
 assert load(LAB/'window.json')['blocked_then_recovered']==32
 a=load(LAB/'audit.json')
 assert a['boot']==a['native']==256 and a['callback_preemption'] and a['queued_path_instruction_delta']==[-17]
 usb=load(LAB/'usb.json')
 assert usb['usb']==[1536,8,20] and sum(row[4] for row in usb['bins'] if row[3]==33)==250
 assert diag['recovery']==112 and diag['stock_spi_traces']==96 and diag['diagnostic_mmio_writes']==0
 assert spi['cases']==320 and spi['ordinary_6B']['cs_to_start_both']==67
 assert 'Ran 124 tests' in (LAB/'unittest.log').read_text() and (LAB/'unittest.log').read_text().strip().endswith('OK')
 assert diag['rejected_pages']==255
 prior=ROOT/'release/W131-PEEK16-WIRED'
 prev='ORCUS-H20-W131-PEEK16-MOUSE.exe'
 assert sha(prior/prev)=='4d02efd9e9410393be0d37ae2f849d13fcbdb2c389dd75f3c549f2751707308d'
 assert sums({p.name:p.read_bytes()for p in prior.iterdir()if p.name!='SHA256SUMS.txt'})==(prior/'SHA256SUMS.txt').read_bytes()
 config=LAB.parent/'W135-LAB';check=LAB.parent/'W136-LAB'
 assert load(config/'native-differential.json')['images_sha256']['W134']==h
 assert (config/'selftest.log').read_text('utf-8-sig').startswith('PASS 328')
 subprocess.run([check/'OrcusCheck136.exe','--test'],check=True)
 with tempfile.TemporaryDirectory(dir=LAB)as td:
  tmp=Path(td);fact=T.IMAGES['mouse']
  file=tmp/fact.filename;b,im=build();b.write(file)
  assert sha(file)==h and Image(file).mem==im.mem
  rep=dict(hardware_tested=False,receiver_changed=False,sensorlock=False,schema='0x0134',artifacts={'mouse':dict(file=file.name,sha256=h)})
  spec=dict(P.PACKAGES['mouse'],name='ORCUS-H20-W134-FIFO-MOUSE.exe',title='ORCUS-H20-W134 FIFO WIRED')
  original,=[x for x in (ROOT/'bin/stock').glob('*.exe') if sha(x)==spec['stock_sha256']]
  rep['mouse']=P._package(original,P._sfx_prefix(original.read_bytes()),spec,tmp,rep,SEVEN,tmp)
  pkg=(tmp/spec['name']).read_bytes();assert digest(pkg)==rep['mouse']['sha256']
  pub=files(LAB,'README.md TIMING.md mock.bin firmware.py fifo.py audit134.py run.py test134.py nested.py late134.py lifecycle134.py window.py verify.py usb.py spi.py checks64.py verify111.py release134.py regression.json spi-regression.json diag.json usb.json motion.json audit.json window.json unittest.log')
  pub.update({spec['name']:pkg,'W134-RELEASE.hex':file.read_bytes(),'manifest.json':json.dumps(rep,indent=2).encode()})
  back=files(prior,prev+' Read131.exe mock.bin detail.bin samples.bin')
  back.update({'STOCK-mouse.exe':original.read_bytes(),'RECOVERY.md':b'ORCUS H20 37B0:0042 mouse only. W131 verified wired rollback. Read131.exe status checks schema 0x0131. STOCK-mouse.exe is the manufacturer fallback. Check hashes and power first. Do not unplug or use on receiver.'})
  publish('W134-RECOVERY',back)
  publish('W134-FIFO-WIRED',pub)
  publish('W135-FACTORY-WIRED',files(config,'README.md FactoryProtocol.cs FactoryTests.cs FactoryForm.cs WiredFactoryTransport.cs build.ps1 OrcusFactory135.exe ReadOnly.cs ReadOnly.exe selftest.log native-differential.json W112-mock.bin W118-mock.bin W127-mock.bin W131-mock.bin W134-mock.bin offline-preview.png'))
  publish('W136-INPUT-CHECK',files(check,'README.md Check136.cs Recovery.cs Protocol.cs WiredGetTransport.cs build.ps1 OrcusCheck136.exe'))
  print(rep)
if __name__=='__main__':main()
