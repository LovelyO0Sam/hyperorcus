import sys,json,tempfile,shutil,hashlib
from pathlib import Path
from firmware76 import *
from receiver29 import build29
from pair import P,SEVEN,hid
def digest(b):return hashlib.sha256(b).hexdigest()
def js(v):return json.dumps(v,indent=2,sort_keys=True).encode()
def sums(d):return ''.join(digest(v)+'  '+k+'\n' for k,v in sorted(d.items())).encode()
def folder(p):
 d={f.name:f.read_bytes() for f in p.iterdir() if f.is_file()}
 assert d.pop('SHA256SUMS.txt')==sums(d);return d
def make():
 rel=ROOT/'release';prev=folder(rel/'W75-R28-DIAGNOSTIC');oldback=folder(rel/'W75-R28-RECOVERY');meta=json.loads(prev['manifest.json'])
 b,mouse=build();r27,rx,rlayout=build29()
 native=json.loads((LAB/'mouse76-native.json').read_text());paired=json.loads((LAB/'paired76-29.json').read_text());rfstats=json.loads((LAB/'w76-rfstats.json').read_text());full=json.loads((LAB/'full76-29.json').read_text())
 assert native['nominal_restore_cases']==24 and rfstats['cases']==27 and len(paired['scenarios'])==8 and full['changed_recipe_abi_cases']==42 and full['core']['native_cases']==645120 and full['receiver_usb']['interleave_cases']==225
 assert (LAB/'unittest.log').read_text().strip().endswith('OK')
 w=ROOT/'control-studio-w76-r29/test-output';r=ROOT/'control-studio-r29'
 assert (w/'tests.txt').read_text(encoding='utf-8-sig').strip().endswith('PASS')
 assert (r/'tests.txt').read_text(encoding='utf-8-sig').strip().endswith('PASS R29 nonce/wire/phase bounds and W76 relay read')
 report=dict(artifacts={},hardware_tested=False,automatic_flash=False,software_pll_default_enabled=False,rf_diagnostic_default_enabled=False,receiver_feedback_default_enabled=False,rf_phase_actuator_enabled_at_boot=False,hardware_sof_capture=False,optical_exposure_verified=False,rx_diagnostic_budget=255,feedback_stride=4,max_mouse_corrections=8,wireless_target_us=64,receiver_cpuapp_changed=False,lease_ticks=16384,soak_ticks=240000,play_ticks=14400000,receiver_layout=rlayout,mouse_allocations=b.allocations)
 with tempfile.TemporaryDirectory(dir=LAB) as d:
  tmp=Path(d)
  for role,im in [('mouse',mouse),('receiver_cpurad',rx),('receiver_cpuapp',None)]:
   fact=T.IMAGES[role];assert sha(fact.path)==fact.sha256;dest=tmp/fact.filename
   if role=='mouse':b.write(dest)
   elif im is None:shutil.copy2(fact.path,dest)
   else:dest.write_bytes(hid.render_image(im,fact))
   parsed=Image(dest);stock=Image(fact.path)
   assert parsed.mem==(im.mem if im is not None else stock.mem) and parsed.entry==stock.entry and parsed.mem.keys()==stock.mem.keys()
   report['artifacts'][role]=dict(file=fact.filename,sha256=sha(dest))
  assert report['artifacts']['receiver_cpuapp']==meta['artifacts']['receiver_cpuapp']
  packages={}
  for role,name,title in [('mouse','ORCUS-H20-W76-MOUSE-ONLY.exe','ORCUS-H20-W76 BOUNDED WIRED WIRELESS PLL'),('receiver','CRYSTAL-8K-R29-RECEIVER-ONLY.exe','CRYSTAL-8K-R29 BOUNDED PHASE FEEDBACK')]:
   spec=dict(P.PACKAGES[role],name=name,title=title)
   stock,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
   report[role]=P._package(stock,P._sfx_prefix(stock.read_bytes()),spec,tmp,report,SEVEN,tmp)
   packages[name]=(tmp/name).read_bytes();assert digest(packages[name])==report[role]['sha256']
 panel={'OrcusW76Diagnostics.exe':(w/'OrcusW76Diagnostics.exe').read_bytes(),'CrystalR29PLL.exe':(r/'CrystalR29PLL.exe').read_bytes(),'ReadR29.exe':(r/'ReadR29.exe').read_bytes(),'README.md':(LAB/'README.md').read_bytes(),'wired-tests.txt':(w/'tests.txt').read_bytes(),'rf-tests.txt':(r/'tests.txt').read_bytes()}
 tests=dict(native=native,paired=paired,relay=rfstats,full=full)
 pub=dict(panel,**packages,verification=js(tests));pub['verification.json']=pub.pop('verification');pub['unittest.log']=(LAB/'unittest.log').read_bytes()
 report['files']={k:digest(v) for k,v in pub.items()};pub['manifest.json']=js(report)
 back={'RECOVERY.md':(LAB/'RECOVERY.md').read_bytes()}
 for role in ('mouse','receiver'):
  name=meta[role]['file'];back[name]=prev[name];assert digest(back[name])==meta[role]['sha256']
  name='STOCK-'+role+'.exe';back[name]=oldback[name];assert digest(back[name])==meta[role]['original_sha256']
 groups={'W76-R29-'+suffix:files for suffix,files in [('DIAGNOSTIC',pub),('PANEL',panel),('RECOVERY',back)]}
 assert all(not (rel/k).exists() for k in groups)
 summary=rel/'W76-R29-SHA256SUMS.txt';assert not summary.exists();allfiles={}
 for name,files in groups.items():
  target=rel/name;target.mkdir()
  for k,v in dict(files,**{'SHA256SUMS.txt':sums(files)}).items():
   assert Path(k).name==k
   with (target/k).open('xb') as f:f.write(v)
   assert (target/k).read_bytes()==v;allfiles[name+'/'+k]=v
  assert folder(target)==files
 with summary.open('xb') as f:f.write(sums(allfiles))
 print(report['mouse'],report['receiver'],report['artifacts'])
if __name__=='__main__':make()
