from pathlib import Path
import ctypes,sys,json,tempfile
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from stack_probe101 import build,module as f
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W63-V3-DPLL-LAB'))
from pair import P,S,T,Image,ROOT,SEVEN,sha
sys.path.append(str(LAB.parent/'W76-R29-WIRELESS-PLL-LAB'))
from release76 import digest,js,sums,folder
def get(n):return json.loads((LAB/n).read_text(encoding='utf-8-sig'))
def make_release():
 rel=ROOT/'release';d=rel/'W101-BOUNDED-STACK-WIRED';recovery=rel/'W101-BOUNDED-STACK-RECOVERY'
 assert not d.exists() and not recovery.exists()
 head=get('headroom-results.json');normal=get('normal-results.json');agg=get('aggregate-results.json')
 assert head['cases']==448 and head['no_extra_stack'] and head['no_peripheral_access'] and head['registers_flags_mask_preserved'] and head['injected_core_register_values']
 assert normal['launch_cases']==72 and normal['stack_equal_at_launch'] and normal['max_stack']==32 and normal['native_mmio_equal'] and normal['callback_cases']==64
 assert normal['invalid_control_cases']==32 and normal['lifecycle_cases']==2 and normal['fallback_cases']==509 and normal['ring']==[208,208] and len(normal['native_rate'])==5
 assert normal['recipes']['stock_spi_traces']==96 and normal['recipes']['changed_recipe_abi_cases']==18
 assert agg['entries']==80 and agg['samples']==5 and agg['budget_zero_no_more_writes']
 assert (LAB/'unittest.log').read_text(encoding='utf-8-sig').strip().endswith('OK')
 a,im=build()
 rep=dict(artifacts={},model_only=True,hardware_tested=False,automatic_flash=False,enabled_by_default=False,receiver_changed=False,sensorlock_verified=False,scope='sampled native CPI SPI entry stack margin',schema='0x0101',privileged_entry_budget=16384,no_extra_stack=True,core_register_values_injected_in_model=True)
 with tempfile.TemporaryDirectory(dir=LAB) as td:
  tmp=Path(td);fact=T.IMAGES['mouse'];assert sha(fact.path)==fact.sha256
  file=tmp/fact.filename;a.write(file);parsed=Image(file);stock=Image(fact.path)
  assert parsed.mem==im.mem and parsed.entry==stock.entry and parsed.mem.keys()==stock.mem.keys()
  b,im2=build();again=tmp/'repeat.hex';b.write(again);assert sha(again)==sha(file)
  rep['artifacts']['mouse']=dict(file=file.name,sha256=sha(file))
  spec=dict(P.PACKAGES['mouse'],name='ORCUS-H20-W101-BOUNDED-STACK-MOUSE.exe',title='ORCUS-H20-W101 BOUNDED STACK WIRED')
  original,=[x for x in (ROOT/'bin/stock').glob('*.exe') if sha(x)==spec['stock_sha256']]
  rep['mouse']=P._package(original,P._sfx_prefix(original.read_bytes()),spec,tmp,rep,SEVEN,tmp)
  package=(tmp/spec['name']).read_bytes();assert digest(package)==rep['mouse']['sha256']
  names=['README.md','REPORT.md','StackBench101.exe','StackBench101.cs','stack_probe101.py','verify_headroom101.py','verify_normal101.py','aggregate101.py','headroom-results.json','normal-results.json','aggregate-results.json','unittest.log','release101.py']
  pub={name:(LAB/name).read_bytes() for name in names};pub[spec['name']]=package;pub['verification.json']=js(dict(headroom=head,normal=normal,aggregate=agg))
  rep['files']={k:digest(v) for k,v in pub.items()};pub['manifest.json']=js(rep)
  back={'RECOVERY.md':(LAB/'RECOVERY.md').read_bytes(),'STOCK-mouse.exe':original.read_bytes()}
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
  with (rel/'W101-BOUNDED-STACK-SHA256SUMS.txt').open('xb') as out:out.write(sums(files))
  print(rep['mouse'],rep['artifacts']);return rep
if __name__=='__main__':make_release()
