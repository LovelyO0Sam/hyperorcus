import sys,json,tempfile,hashlib
from pathlib import Path
from firmware79 import *
sys.path.append(str(LAB.parent/'W76-R29-WIRELESS-PLL-LAB'))
from release76 import digest,js,sums,folder
from pair import P,SEVEN

def make():
 rel=ROOT/'release';prev=folder(rel/'W78-R29-DIAGNOSTIC');back0=folder(rel/'W78-R29-RECOVERY');meta=json.loads(prev['manifest.json']);b,mouse=build()
 boundary=json.loads((LAB/'boundary79.json').read_text());rfstats=json.loads((LAB/'rfstats79.json').read_text());full=json.loads((LAB/'full79-29.json').read_text());diag=json.loads((LAB/'diag79.json').read_text());assert diag['cases']==7 and boundary['cases']==120 and boundary['ack_mmio_writes']==0 and boundary['only_cc3_write'] and boundary['repeated_applied']==8 and len(boundary['faults'])==9 and rfstats['cases']==27 and full['changed_recipe_abi_cases']==42 and full['core']['native_cases']==645120 and full['receiver_usb']['interleave_cases']==225
 assert (LAB/'unittest.log').read_text().strip().endswith('OK') and (LAB/'wired-tests.txt').read_text(encoding='utf-8-sig').strip().endswith('PASS') and (LAB/'rf-tests.txt').read_text(encoding='utf-8-sig').strip().endswith('PASS R29 nonce/wire/phase bounds and W79 relay read')
 # W76 software RF actuator was removed; keep actual R29 binary unchanged, not a new receiver build.
 report=dict(artifacts=dict(meta['artifacts']),hardware_tested=False,automatic_flash=False,receiver_unchanged=True,receiver_feedback_default_enabled=False,rf_phase_actuator_enabled_at_boot=False,rf_phase_actuator_present=True,max_corrections_per_boot=8,one_direction_extension_us=1,cc3_only=True,hardware_sof_capture=False,optical_exposure_verified=False,mouse_allocations=b.allocations,receiver=meta['receiver'])
 with tempfile.TemporaryDirectory(dir=LAB) as d:
  tmp=Path(d);fact=T.IMAGES['mouse'];dest=tmp/fact.filename;b.write(dest);stock=Image(fact.path);parsed=Image(dest);assert parsed.mem==mouse.mem and parsed.entry==stock.entry and parsed.mem.keys()==stock.mem.keys()
  report['artifacts']['mouse']=dict(file=fact.filename,sha256=sha(dest));name='ORCUS-H20-W79-MOUSE-ONLY.exe';spec=dict(P.PACKAGES['mouse'],name=name,title='ORCUS-H20-W79 QUEUE DIAGNOSTICS');orig,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
  report['mouse']=P._package(orig,P._sfx_prefix(orig.read_bytes()),spec,tmp,report,SEVEN,tmp);package=(tmp/name).read_bytes();assert digest(package)==report['mouse']['sha256']
 rn=meta['receiver']['file'];assert digest(prev[rn])==meta['receiver']['sha256']
 panel={k:(LAB/k).read_bytes() for k in ('OrcusW79Diagnostics.exe','CrystalR29W79PLL.exe','ReadR29W79.exe','ReadW79.exe','Read79Diag.exe','README.md','wired-tests.txt','rf-tests.txt','diag-tests.txt')}
 pub=dict(panel,**{name:package,rn:prev[rn],'verification.json':js(dict(boundary=boundary,relay=rfstats,full=full,diagnostics=diag)),'unittest.log':(LAB/'unittest.log').read_bytes()})
 report['files']={k:digest(v) for k,v in pub.items()};pub['manifest.json']=js(report)
 back={'RECOVERY.md':(LAB/'RECOVERY.md').read_bytes()}
 for role in ('mouse','receiver'):
  fname=meta[role]['file'];back[fname]=prev[fname];assert digest(back[fname])==meta[role]['sha256'];fname='STOCK-'+role+'.exe';back[fname]=back0[fname];assert digest(back[fname])==meta[role]['original_sha256']
 groups={'W79-R29-'+suffix:files for suffix,files in [('DIAGNOSTIC',pub),('PANEL',panel),('RECOVERY',back)]};assert all(not (rel/k).exists() for k in groups)
 summary=rel/'W79-R29-SHA256SUMS.txt';assert not summary.exists();allfiles={}
 for dirname,files in groups.items():
  target=rel/dirname;target.mkdir()
  for k,v in dict(files,**{'SHA256SUMS.txt':sums(files)}).items():
   assert Path(k).name==k
   with (target/k).open('xb') as f:f.write(v)
   assert (target/k).read_bytes()==v;allfiles[dirname+'/'+k]=v
  assert folder(target)==files
 with summary.open('xb') as f:f.write(sums(allfiles))
 print(report['mouse'],report['receiver'],report['artifacts'])
if __name__=='__main__':make()