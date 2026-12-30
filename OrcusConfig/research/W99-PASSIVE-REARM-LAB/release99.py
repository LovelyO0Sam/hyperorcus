from pathlib import Path
import ctypes,sys,json,tempfile
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from bounded_observer import build,module as f
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W63-V3-DPLL-LAB'))
from pair import P,S,T,Image,ROOT,SEVEN,sha
sys.path.append(str(LAB.parent/'W76-R29-WIRELESS-PLL-LAB'))
from release76 import digest,js,sums,folder
def get(n):return json.loads((LAB/n).read_text(encoding='utf-8-sig'))
def make_release():
 rel=ROOT/'release';d=rel/'W99-BOUNDED-PASSIVE-SPI-WIRED';recovery=rel/'W99-BOUNDED-PASSIVE-SPI-RECOVERY'
 assert not d.exists() and not recovery.exists()
 bounded=get('bounded-results.json');normal=get('bounded-normal-results.json');ring=get('ring-rate-results.json');pair=get('pairing-results.json')
 assert bounded['default_off'] and bounded['invalid_control_cases']==32 and bounded['lifecycle_cases']==2 and bounded['no_control_mmio'] and bounded['max_start_opportunities']==16384
 assert normal['callback_cases']==128 and normal['fallback_cases']==509 and normal['phase_cases']==864 and normal['recipes']['stock_spi_traces']==96 and normal['recipes']['changed_recipe_abi_cases']==18
 assert normal['max_default_off_stack']==32 and normal['max_armed_stack']==72
 assert ring['ring']==[208,208] and len(ring['native_rate'])==5 and pair['case_count']==10
 assert (LAB/'unittest.log').read_text(encoding='utf-8-sig').strip().endswith('OK')
 # Earlier unbounded observer prototype evidence is separate from final bounded image.
 assert 'PASS native START saved registers, APSR, exact original peripheral writes 192' in (LAB/'verify_observer.log').read_text(encoding='utf-8-sig')
 a,im=build()
 rep=dict(artifacts={},model_only=True,hardware_tested=False,automatic_flash=False,enabled_by_default=False,receiver_changed=False,sensorlock_verified=False,budget_native_start_opportunities=16384,
          schema='0x0299',physical_timestamp=False,measurement='software time from post-START qualification to native motion callback',observer_base='stock W70 passive observer with START anchor, bounded RAM-only control')
 with tempfile.TemporaryDirectory(dir=LAB) as td:
  tmp=Path(td);fact=T.IMAGES['mouse'];assert sha(fact.path)==fact.sha256
  file=tmp/fact.filename;a.write(file);parsed=Image(file);stock=Image(fact.path)
  assert parsed.mem==im.mem and parsed.entry==stock.entry and parsed.mem.keys()==stock.mem.keys()
  rep['artifacts']['mouse']=dict(file=file.name,sha256=sha(file))
  b,im2=build();again=tmp/'repeat.hex';b.write(again);assert sha(again)==sha(file)
  spec=dict(P.PACKAGES['mouse'],name='ORCUS-H20-W99-BOUNDED-PASSIVE-SPI-MOUSE.exe',title='ORCUS-H20-W99 BOUNDED PASSIVE SPI WIRED')
  original,=[x for x in (ROOT/'bin/stock').glob('*.exe') if sha(x)==spec['stock_sha256']]
  rep['mouse']=P._package(original,P._sfx_prefix(original.read_bytes()),spec,tmp,rep,SEVEN,tmp)
  package=(tmp/spec['name']).read_bytes();assert digest(package)==rep['mouse']['sha256']
  names=['README.md','PassiveBench99.exe','PassiveBench99.cs','PLAN.md','start_observer.py','bounded_observer.py','verify_observer.py','verify_pairing.py','verify_bounded.py','verify_bounded_normal.py','verify_ring_rate.py','pairing-results.json','bounded-results.json','bounded-normal-results.json','ring-rate-results.json','unittest.log','verify_observer.log','release99.py']
  pub={name:(LAB/name).read_bytes() for name in names};pub[spec['name']]=package
  pub['verification.json']=js(dict(bounded=bounded,normal=normal,ring=ring,prior_passive_pairing=pair))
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
  with (rel/'W99-BOUNDED-PASSIVE-SPI-SHA256SUMS.txt').open('xb') as out:out.write(sums(files))
  print(rep['mouse'],rep['artifacts']);return rep
if __name__=='__main__':make_release()
