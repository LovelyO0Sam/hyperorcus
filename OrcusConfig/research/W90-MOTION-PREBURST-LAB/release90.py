from pathlib import Path
import json,sys,tempfile,shutil
from dual_preburst import make
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/"W63-V3-DPLL-LAB"))
from pair import P,S,T,Image,ROOT,SEVEN,sha
sys.path.append(str(LAB.parent/"W76-R29-WIRELESS-PLL-LAB"))
from release76 import digest,js,sums,folder
def make_release():
 rel=ROOT/'release';d=rel/'W90-DUAL-GATE-WIRED-BENCH';recovery=rel/'W90-DUAL-GATE-RECOVERY'
 assert not d.exists() and not recovery.exists()
 def data(n):return json.loads((LAB/n).read_text())
 gates=data('preburst-native.json');bounded=data('dynamic-faults.json');safe=data('gate90-safety.json');normal=data('gate-W90-normal.json')
 assert gates['model_only'] and bounded['model_only'] and safe['model_only'] and normal['model_only']
 assert gates['variants']['54']['histogram']==[16,16,0,0] and gates['variants']['56']['histogram']==[16,16,0,0]
 assert gates['variants']['54']['only_slots']==[54,91] and gates['variants']['56']['only_slots']==[56,91] and gates['variants']['mode_refused']==252
 assert bounded['results']['plain_no_gpio_reads']==8 and len(bounded['results'])==13 and all(bounded['results'].values())
 assert safe['worker']['full_sessions']==3 and safe['worker']['deferred_fault_restore']==1
 assert safe['recipes']['spi_cases']==96 and safe['recipes']['recipe_abi_cases']==42 and safe['wired']['direct_cases']==1600 and safe['wired']['interleave_cases']==150
 assert normal['results']['single_status_W90']['native_status_cases']==1024
 assert normal['results']['tail_queue_W90']['phase_lifecycle_isolation_cases']==3
 assert (LAB/'unittest.log').read_text().strip().endswith('OK')
 a,im,fn,_=make(54);rep=dict(artifacts={},model_only=True,hardware_tested=False,automatic_flash=False,enabled_by_default=False,
                            receiver_changed=False,based_on='W63 independent bench; W88 daily baseline untouched',sensorlock_verified=False,
                            gate_b=[54,56],spi_read=91,compare_gap_us=[37,35],max_experimental_frames=32,mode_allowlist=[0,1,11,13],motion_observation="before B and before SPI burst")
 with tempfile.TemporaryDirectory(dir=LAB) as td:
  tmp=Path(td);fact=T.IMAGES['mouse'];assert sha(fact.path)==fact.sha256
  f=tmp/fact.filename;a.write(f);parsed=Image(f);stock=Image(fact.path)
  assert parsed.mem==im.mem and parsed.entry==stock.entry and parsed.mem.keys()==stock.mem.keys()
  rep['artifacts']['mouse']=dict(file=f.name,sha256=sha(f))
  # Repeat from clean independent builder and verify exact image, not merely package name.
  b,im2,_,_=make(54);again=tmp/'repeat.hex';b.write(again);assert sha(again)==sha(f)
  spec=dict(P.PACKAGES['mouse'],name='ORCUS-H20-W90-DUAL-GATE-MOUSE-BENCH.exe',title='ORCUS-H20-W90 DUAL GATE WIRED BENCH')
  original,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
  rep['mouse']=P._package(original,P._sfx_prefix(original.read_bytes()),spec,tmp,rep,SEVEN,tmp)
  package=(tmp/spec['name']).read_bytes();assert digest(package)==rep['mouse']['sha256']
  pub={spec['name']:package,'GateBench90.exe':(LAB/'GateBench90.exe').read_bytes(),'GateBench.cs':(LAB/'GateBench.cs').read_bytes(),
       'README.md':(LAB/'README.md').read_bytes(),'verification.json':js(dict(gates=gates,bounded=bounded,safety=safe,normal=normal)),
       'dual_preburst.py':(LAB/'dual_preburst.py').read_bytes(),'dynamic_faults.py':(LAB/'dynamic_faults.py').read_bytes(),
       'gate90_safety.py':(LAB/'gate90_safety.py').read_bytes(),'normal90.py':(LAB/'normal90.py').read_bytes()}
  rep['files']={k:digest(v) for k,v in pub.items()};pub['manifest.json']=js(rep)
  back={'RECOVERY.md':(LAB/'RECOVERY.md').read_bytes(),'STOCK-mouse.exe':original.read_bytes()}
  for ver in ('W81-R31','W87-R37','W88-R38'):
   prev=folder(rel/(ver+'-DIAGNOSTIC'));meta=json.loads(prev['manifest.json']);fname=meta['mouse']['file'];back[fname]=prev[fname];assert digest(back[fname])==meta['mouse']['sha256']
  allfiles={}
  for target,files in [(d,pub),(recovery,back)]:
   target.mkdir()
   for k,v in dict(files,**{'SHA256SUMS.txt':sums(files)}).items():
    assert Path(k).name==k
    with (target/k).open('xb') as out:out.write(v)
    assert (target/k).read_bytes()==v;allfiles[target.name+'/'+k]=v
   assert folder(target)==files
  with (rel/'W90-DUAL-GATE-SHA256SUMS.txt').open('xb') as f2:f2.write(sums(allfiles))
  print(rep['mouse'],rep['artifacts']);return rep
if __name__=='__main__':make_release()