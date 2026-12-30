from pathlib import Path
import ctypes,sys,json,tempfile
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from prep104 import build,module as f
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W63-V3-DPLL-LAB'))
from pair import P,S,T,Image,ROOT,SEVEN,sha
sys.path.append(str(LAB.parent/'W76-R29-WIRELESS-PLL-LAB'))
from release76 import digest,js,sums,folder
def get(n):return json.loads((LAB/n).read_text(encoding='utf-8-sig'))
def make_release():
 rel=ROOT/'release';d=rel/'W104-FAST-PREP-WIRED';recovery=rel/'W104-FAST-PREP-RECOVERY'
 assert not d.exists() and not recovery.exists()
 native=get('results104.json');normal=get('normal-results.json');nested=get('nested-results.json')
 assert native['native_calls']==192 and native['fault_cases']==5 and native['wrap_cases']==60 and native['no_extra_stack'] and native['maximum_stack']==32 and native['unchanged_mmio_and_all_return_registers']
 assert nested['nested_native_entry_and_exit'] and nested['outer_stale_anchor_rejected'] and nested['extra_stack']==0
 assert normal['callback_cases']==64 and normal['callback_bytes_unchanged'] and normal['invalid_control_cases']==32 and normal['lifecycle_cases']==2 and normal['fallback_cases']==509 and normal['ring']==[208,208]
 assert normal['recipes']['stock_spi_traces']==96 and normal['recipes']['changed_recipe_abi_cases']==18 and len(normal['native_rate'])==5
 assert (LAB/'unittest.log').read_text(encoding='utf-8-sig').strip().endswith('OK')
 a,im=build()
 rep=dict(artifacts={},model_only=True,hardware_tested=False,automatic_flash=False,enabled_by_default=False,receiver_changed=False,sensorlock_verified=False,scope='same invocation software entry-to-START mark, not optical data',schema='0x0104',entry_budget=16384,no_extra_stack=True)
 with tempfile.TemporaryDirectory(dir=LAB) as td:
  tmp=Path(td);fact=T.IMAGES['mouse'];assert sha(fact.path)==fact.sha256
  file=tmp/fact.filename;a.write(file);parsed=Image(file);stock=Image(fact.path)
  assert parsed.mem==im.mem and parsed.entry==stock.entry and parsed.mem.keys()==stock.mem.keys()
  b,im2=build();again=tmp/'repeat.hex';b.write(again);assert sha(again)==sha(file)
  rep['artifacts']['mouse']=dict(file=file.name,sha256=sha(file))
  spec=dict(P.PACKAGES['mouse'],name='ORCUS-H20-W104-FAST-PREP-MOUSE.exe',title='ORCUS-H20-W104 FAST PREP WIRED')
  original,=[x for x in (ROOT/'bin/stock').glob('*.exe') if sha(x)==spec['stock_sha256']]
  rep['mouse']=P._package(original,P._sfx_prefix(original.read_bytes()),spec,tmp,rep,SEVEN,tmp)
  package=(tmp/spec['name']).read_bytes();assert digest(package)==rep['mouse']['sha256']
  names=['View104.cs','View104.exe','scope104.py','latch.py','counts.py','counts.json','rf_gap.py','rf_gap.json','status102.txt','checks.log','README.md','PrepBench104.exe','PrepBench104.cs','prep104.py','verify104.py','nested104.py','normal104.py','results104.json','nested-results.json','normal-results.json','unittest.log','release104.py']
  pub={name:(LAB/name).read_bytes() for name in names};pub[spec['name']]=package;pub['verification.json']=js(dict(native=native,normal=normal,nested=nested))
  rep['files']={k:digest(v) for k,v in pub.items()};pub['manifest.json']=js(rep)
  back={'RECOVERY.md':(LAB/'RECOVERY.md').read_bytes(),'STOCK-mouse.exe':original.read_bytes()}
  prev=folder(rel/'W102-ZERO-STACK-PREP-WIRED')
  fname=json.loads(prev['manifest.json'])['mouse']['file']
  assert digest(prev[fname])=='1d536c00ca7ee71d74a7800a07f8df37e119468c6bbe0baad21027d61efb785a'
  back[fname]=prev[fname]
  for ver in ('W81-R31','W86-R36'):
   prev=folder(rel/(ver+'-DIAGNOSTIC'));meta=json.loads(prev['manifest.json']);fname=meta['mouse']['file'];back[fname]=prev[fname];assert digest(back[fname])==meta['mouse']['sha256']
  files={}
  for target,items in ((d,pub),(recovery,back)):
   target.mkdir()
   for k,v in dict(items,**{'SHA256SUMS.txt':sums(items)}).items():
    assert Path(k).name==k
    with (target/k).open('xb') as out:out.write(v)
    assert (target/k).read_bytes()==v;files[target.name+'/'+k]=v
   assert folder(target)==items
  assert len(files)==len(pub)+len(back)+2
  print(rep['mouse'],rep['artifacts']);return rep
if __name__=='__main__':make_release()

