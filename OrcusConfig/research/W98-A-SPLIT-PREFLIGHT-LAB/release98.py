from pathlib import Path
import json,sys,tempfile,shutil
from split98 import make
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/"W63-V3-DPLL-LAB"))
from pair import P,S,T,Image,ROOT,SEVEN,sha
sys.path.append(str(LAB.parent/"W76-R29-WIRELESS-PLL-LAB"))
from release76 import digest,js,sums,folder
def make_release():
 rel=ROOT/'release';d=rel/'W98-A-SPLIT-PREFLIGHT-WIRED-BENCH';recovery=rel/'W98-A-SPLIT-PREFLIGHT-RECOVERY'
 assert not d.exists() and not recovery.exists()
 def data(n):return json.loads((LAB/n).read_text(encoding='utf-8-sig'))
 gates=data('triplet-native.json');bounded=data('abba-faults.json');safe=data('gate98-safety.json');normal=data('gate-W98-normal.json');abba=data('abba-native.json')
 assert all(k['model_only'] for k in (gates,bounded,safe,normal,abba))
 for close in ('54','56'):
  assert gates['variants'][close]['histogram']==[4]*8 and gates['variants'][close]['reads']==96
 assert abba['frames']==32 and abba['reads']==96 and abba['schedule']==[54]*8+[56]*16+[54]*8 and abba['histogram']==[16]+[0]*14+[16] and abba['restored']
 assert bounded['results']['rejected']==249 and all(bounded['results'].values()) and len(bounded['results'])==5
 assert safe['worker']['full_sessions']==3 and safe['worker']['deferred_fault_restore']==1
 assert safe['recipes']['spi_cases']==96 and safe['recipes']['recipe_abi_cases']==42 and safe['wired']['direct_cases']==1600 and safe['wired']['interleave_cases']==150
 assert normal['results']['single_status_W98']['native_status_cases']==1024
 assert normal['results']['tail_queue_W98']['phase_lifecycle_isolation_cases']==6
 assert (LAB/'unittest.log').read_text(encoding='utf-8-sig').strip().endswith('OK')
 trace=data('trace98-results.json');assert len({tuple(x['trace']) for x in trace['early']})==6 and trace['reset'][0]['restart_frames']==1 and trace['reset'][1]['restart_frames']==0 and trace['budget']['completed_frames']==32
 proof=data('results.json');assert len(proof['cases'])==36 and proof['accepted']==4 and proof['second_guard_faults']==2
 arms=data('arm98-results.json');assert len(arms['arm_cases'])==7 and arms['rollover_compare']==[38,38]
 a,im,fn,_=make(54);rep=dict(artifacts={},model_only=True,hardware_tested=False,automatic_flash=False,enabled_by_default=False,
                            receiver_changed=False,based_on='W92 independent bench; W86 prior daily baseline untouched',sensorlock_verified=False,compare_event_A=38,preflight_A=[43,44],absolute_launch_A=[46,47],
                            gate_b=[54,56],spi_read=91,compare_gap_us=[37,35],max_experimental_frames=32,mode_allowlist=[0,1,11,13,15,17,19],abba_schedule=[54]*8+[56]*16+[54]*8,motion_observation="before B and before SPI burst OR 64/74/84us pre-burst triplet")
 with tempfile.TemporaryDirectory(dir=LAB) as td:
  tmp=Path(td);fact=T.IMAGES['mouse'];assert sha(fact.path)==fact.sha256
  f=tmp/fact.filename;a.write(f);parsed=Image(f);stock=Image(fact.path)
  assert parsed.mem==im.mem and parsed.entry==stock.entry and parsed.mem.keys()==stock.mem.keys()
  rep['artifacts']['mouse']=dict(file=f.name,sha256=sha(f))
  # Repeat from clean independent builder and verify exact image, not merely package name.
  b,im2,_,_=make(54);again=tmp/'repeat.hex';b.write(again);assert sha(again)==sha(f)
  spec=dict(P.PACKAGES['mouse'],name='ORCUS-H20-W98-A-SPLIT-PREFLIGHT-MOUSE-BENCH.exe',title='ORCUS-H20-W98 A SPLIT PREFLIGHT WIRED BENCH')
  original,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
  rep['mouse']=P._package(original,P._sfx_prefix(original.read_bytes()),spec,tmp,rep,SEVEN,tmp)
  package=(tmp/spec['name']).read_bytes();assert digest(package)==rep['mouse']['sha256']
  pub={spec['name']:package,'GateBench98.exe':(LAB/'GateBench98.exe').read_bytes(),'GateBench98.cs':(LAB/'GateBench98.cs').read_bytes(),'NativeProtocol98.cs':(LAB/'NativeProtocol98.cs').read_bytes(),
       'README.md':(LAB/'README.md').read_bytes(),'verification.json':js(dict(gates=gates,bounded=bounded,safety=safe,normal=normal,abba=abba)),
       'split98.py':(LAB/'split98.py').read_bytes(),'verify_trace98.py':(LAB/'verify_trace98.py').read_bytes(),'verify98.py':(LAB/'verify98.py').read_bytes(),'results.json':(LAB/'results.json').read_bytes(),'arm98.py':(LAB/'arm98.py').read_bytes(),'arm98-results.json':(LAB/'arm98-results.json').read_bytes(),'trace98-results.json':(LAB/'trace98-results.json').read_bytes(),'abba98.py':(LAB/'abba98.py').read_bytes(),'fault98.py':(LAB/'fault98.py').read_bytes(),
       'gate98_safety.py':(LAB/'gate98_safety.py').read_bytes(),'normal98.py':(LAB/'normal98.py').read_bytes()}
  rep['files']={k:digest(v) for k,v in pub.items()};pub['manifest.json']=js(rep)
  back={'RECOVERY.md':(LAB/'RECOVERY.md').read_bytes(),'STOCK-mouse.exe':original.read_bytes()}
  for ver in ('W81-R31','W86-R36'):
   prev=folder(rel/(ver+'-DIAGNOSTIC'));meta=json.loads(prev['manifest.json']);fname=meta['mouse']['file'];back[fname]=prev[fname];assert digest(back[fname])==meta['mouse']['sha256']
  allfiles={}
  for target,files in [(d,pub),(recovery,back)]:
   target.mkdir()
   for k,v in dict(files,**{'SHA256SUMS.txt':sums(files)}).items():
    assert Path(k).name==k
    with (target/k).open('xb') as out:out.write(v)
    assert (target/k).read_bytes()==v;allfiles[target.name+'/'+k]=v
   assert folder(target)==files
  with (rel/'W98-A-SPLIT-PREFLIGHT-SHA256SUMS.txt').open('xb') as f2:f2.write(sums(allfiles))
  print(rep['mouse'],rep['artifacts']);return rep
if __name__=='__main__':make_release()




