from pathlib import Path
import json,sys,tempfile,shutil
from bounded_gate_sense import make
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/"W63-V3-DPLL-LAB"))
from pair import P,S,T,Image,ROOT,SEVEN,sha
sys.path.append(str(LAB.parent/"W76-R29-WIRELESS-PLL-LAB"))
from release76 import digest,js,sums,folder
def make_release():
 rel=ROOT/'release';d=rel/'W89-G37-WIRED-BENCH';recovery=rel/'W89-G37-RECOVERY'
 assert not d.exists() and not recovery.exists()
 def data(n):return json.loads((LAB/n).read_text())
 gates=data('gate-window-native.json');bounded=data('bounded-gate-native.json');safe=data('gate-safety.json');normal=data('gate-W89-normal.json')
 assert gates['model_only'] and bounded['model_only'] and safe['model_only'] and normal['model_only']
 assert bounded['results']['54']['restore_verified'] and bounded['results']['54']['max_frames']==32 and bounded['results']['54']['rejected_non_plain_modes']==253
 assert bounded['results']['54']['sense_gpio_histogram']==[8]*4 and bounded['results']['54']['post_restore_histogram']==[8]*4
 assert safe['worker']['full_sessions']==3 and safe['worker']['deferred_fault_restore']==1
 assert safe['recipes']['spi_cases']==96 and safe['recipes']['recipe_abi_cases']==42 and safe['wired']['direct_cases']==1600 and safe['wired']['interleave_cases']==150
 assert normal['results']['single_status_W89']['native_status_cases']==1024
 assert normal['results']['tail_queue_W89']['phase_lifecycle_isolation_cases']==2
 assert (LAB/'unittest.log').read_text().strip().endswith('OK')
 a,im,fn,_=make(54);rep=dict(artifacts={},model_only=True,hardware_tested=False,automatic_flash=False,enabled_by_default=False,
                            receiver_changed=False,based_on='W63 independent bench; W88 daily baseline untouched',sensorlock_verified=False,
                            gate_b=54,spi_read=91,compare_gap_us=37,max_experimental_frames=32,mode_allowlist=[0,1,11])
 with tempfile.TemporaryDirectory(dir=LAB) as td:
  tmp=Path(td);fact=T.IMAGES['mouse'];assert sha(fact.path)==fact.sha256
  f=tmp/fact.filename;a.write(f);parsed=Image(f);stock=Image(fact.path)
  assert parsed.mem==im.mem and parsed.entry==stock.entry and parsed.mem.keys()==stock.mem.keys()
  rep['artifacts']['mouse']=dict(file=f.name,sha256=sha(f))
  # Repeat from clean independent builder and verify exact image, not merely package name.
  b,im2,_,_=make(54);again=tmp/'repeat.hex';b.write(again);assert sha(again)==sha(f)
  spec=dict(P.PACKAGES['mouse'],name='ORCUS-H20-W89-G37-MOUSE-BENCH.exe',title='ORCUS-H20-W89 G37 WIRED BENCH')
  original,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
  rep['mouse']=P._package(original,P._sfx_prefix(original.read_bytes()),spec,tmp,rep,SEVEN,tmp)
  package=(tmp/spec['name']).read_bytes();assert digest(package)==rep['mouse']['sha256']
  pub={spec['name']:package,'GateBench89.exe':(LAB/'GateBench89.exe').read_bytes(),'GateBench.cs':(LAB/'GateBench.cs').read_bytes(),
       'README.md':(LAB/'README.md').read_bytes(),'verification.json':js(dict(gates=gates,bounded=bounded,safety=safe,normal=normal)),
       'gate_window.py':(LAB/'gate_window.py').read_bytes(),'bounded_gate_sense.py':(LAB/'bounded_gate_sense.py').read_bytes(),
       'gate_safety.py':(LAB/'gate_safety.py').read_bytes(),'normal89.py':(LAB/'normal89.py').read_bytes()}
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
  with (rel/'W89-G37-SHA256SUMS.txt').open('xb') as f2:f2.write(sums(allfiles))
  print(rep['mouse'],rep['artifacts']);return rep
if __name__=='__main__':make_release()