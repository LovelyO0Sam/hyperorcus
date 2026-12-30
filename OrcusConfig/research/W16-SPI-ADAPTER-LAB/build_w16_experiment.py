"""Package the authored minimal W16 experimental candidate and stock recovery.
No updater execution; original registered updater executable and launcher are preserved.
Requires explicit manual user flashing. Not a hardware-validated SensorLock implementation.
"""
import hashlib,json,shutil,tempfile,zipfile
from pathlib import Path
from lifecycle_replay import build_lifecycle
from ORCUS import target as T,sensor as S,package as P
from superlamzu.hexfile import Image
LAB=Path(__file__).resolve().parent;ROOT=LAB.parents[1]
OUT=ROOT/'release'/'W16B-FRAMESYNC-EXPERIMENT-WIRED'
TITLE='ORCUS H20 W16B WIRED FRAME SYNC EXPERIMENT - MOUSE ONLY'
NAME='ORCUS-H20-W16B-FRAMESYNC-EXPERIMENT-MOUSE-ONLY.exe'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build_package():
 assert __debug__
 if OUT.exists():raise RuntimeError('Output already exists; will not overwrite')
 from verify_w16b import checks as run_tests
 candidate=build_lifecycle()
 replay=run_tests(candidate)
 b,im,fn,wrappers=candidate;checks=S.verify(b);fact=T.IMAGES['mouse'];original=fact.path;before=sha(original);assert before==fact.sha256
 candidates=[p for p in (ROOT/'bin'/'stock').glob('*.exe') if sha(p)==P.PACKAGES['mouse']['stock_sha256']];assert len(candidates)==1;stock=candidates[0]
 old=ROOT/'release'/'LOW-LATENCY-W15-R14'/'ORCUS-H20-8K-W15-MOUSE-ONLY.exe';assert old.is_file();oldhash=sha(old)
 seven=Path(r'C:\Program Files\7-Zip\7z.exe');assert seven.is_file()
 with tempfile.TemporaryDirectory(dir=LAB,prefix='w16-stage-') as tmp:
  stage=Path(tmp);preview=stage/'preview';preview.mkdir();dest=preview/fact.filename;b.write(dest)
  parsed=Image(dest);assert parsed.mem==im.mem and parsed.entry==im.entry and parsed.mem.keys()==Image(original).mem.keys()
  image_sha=sha(dest);report={'artifacts':{'mouse':{'file':dest.name,'sha256':image_sha}}}
  spec=dict(P.PACKAGES['mouse'],name=NAME,title=TITLE)
  package=P._package(stock,P._sfx_prefix(stock.read_bytes()),spec,preview,report,seven,stage)
  publish=stage/'deliver';publish.mkdir();shutil.copy2(stage/NAME,publish/NAME);shutil.copy2(dest,publish/'W16-EXPERIMENT-MOUSE.hex');shutil.copy2(stock,publish/'RECOVERY-ORCUS-STOCK-MOUSE.exe');shutil.copy2(old,publish/'RECOVERY-W15-MOUSE-ONLY.exe');shutil.copy2(LAB/'W16-Control.exe',publish/'W16-Control.exe');shutil.copy2(LAB/'W16LabConsole.cs',publish/'W16LabConsole.cs')
  assert oldhash=='5216d811a70bdac34324b608244b7bfad337f47fb4e4d9d53c77c4921ffa2ee2'
  assert sha(publish/'W16-Control.exe')=='cd68175bacf4eeeb2330f4c9b04b0d4cff4cad855d7f1a34ad93923cf60ffaaa'
  shutil.copy2(LAB/'W16B.md',publish/'README.md')
  (publish/'offline-tests.json').write_text(json.dumps(replay,indent=2))
  manifest=dict(experiment='W16 wired only; minimal stock 0.0.1.9 branch, not W15 feature set',hardware_tested=False,physical_exposure_verified=False,default_enabled=False,receiver_modified=False,source_stock_sha256=before,verified_native_recipe_checks=checks,remaining_pool_total=sum(z-a for a,z in b.pools),candidate_hex_sha256=image_sha,installer=package,files={p.name:sha(p) for p in publish.iterdir() if p.is_file()})
  (publish/'W16-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
  assert sha(original)==before and sha(stock)==P.PACKAGES['mouse']['stock_sha256'] and sha(old)==oldhash
  # Only create a new release after all artifacts and registered updater round-trip are verified.
  shutil.copytree(publish,OUT)
 with zipfile.ZipFile(OUT.parent/(OUT.name+'.zip'),'x',zipfile.ZIP_DEFLATED) as z:
  for p in sorted(OUT.iterdir()):z.write(p,p.name)
 print(json.dumps(dict(path=str(OUT),candidate_hex_sha256=manifest['candidate_hex_sha256'],installer_sha256=sha(OUT/NAME),control_sha256=sha(OUT/'W16-Control.exe'),zip_sha256=sha(OUT.parent/(OUT.name+'.zip')),remaining_pool_total=manifest['remaining_pool_total'],hardware_tested=False),indent=2))
if __name__=='__main__':build_package()
