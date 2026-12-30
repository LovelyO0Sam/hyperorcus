from pathlib import Path
import hashlib,shutil,sys,json,tempfile
here=Path(__file__).resolve().parent
rel=here.parents[1]/'release'
sys.path.insert(0,str(here.parent/'W118-LAB'))
from firmware import build
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(path):
 entries={i.name:sha(i) for i in path.iterdir() if i.name!='SHA256SUMS.txt'}
 assert ''.join(v+'  '+k+'\n' for k,v in sorted(entries.items()))==(path/'SHA256SUMS.txt').read_text()
 print(path.name,len(entries))
 return entries
assert __debug__
fw=rel/'W118-HOTPATH-QUEUE-WIRED'
back=rel/'W118-HOTPATH-QUEUE-RECOVERY'
assert verify(fw)['ORCUS-H20-W118-HOTPATH-QUEUE-MOUSE.exe']=='1a93348149a7f7fdccd90d849e2e4bd24f0a62a678ba30611302de1d29c1b78a'
assert verify(back)['ORCUS-H20-W112-HOTPATH-MOUSE.exe']=='63e3535d9ea326887cb8ca1caa0c71fa3500e070d9e248ca867b0db3232c6e33'
assert sha(back/'STOCK-mouse.exe')==json.loads((fw/'manifest.json').read_text())['rollback']['manufacturer']['sha256']
with tempfile.TemporaryDirectory() as td:
 out=Path(td)/'rebuild.hex'
 build()[0].write(out)
 assert sha(out)==sha(fw/'W118-RELEASE.hex')=='aed6ff05a38aa90441ea62708ed9e7b726d0ec97e3c713b7c01f79cbe04195e7'
for f in ['spi-regression.json','release-regression.json']:
 assert json.loads((here.parent/'W118-LAB'/f).read_text())==json.loads((fw/f).read_text())
dest=rel/'20261228-W118-ACCEPTANCE'
for src in (fw,back):
 target=dest/src.name
 if not target.exists():shutil.copytree(src,target)
 assert verify(target)==verify(src)
