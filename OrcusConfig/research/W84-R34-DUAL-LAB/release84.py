from pathlib import Path
import sys,json,tempfile,shutil
from firmware84 import *
from receiver34 import build34 as build_receiver34
LAB=Path(__file__).resolve().parent
sys.path.append(str(LAB.parent/'W76-R29-WIRELESS-PLL-LAB'))
from release76 import digest,js,sums,folder
from pair import P,SEVEN,hid

def make():
 rel=ROOT/'release';prev=folder(rel/'W81-R31-DIAGNOSTIC');back0=folder(rel/'W81-R31-RECOVERY');meta=json.loads(prev['manifest.json']);b,mouse=build();_,rx,rlayout=build_receiver34()
 def data(name):return json.loads((LAB/(name+'.json')).read_text())
 full=data('full84-29');usb=data('usb34');dual=data('dual');boundary=data('boundary84');guards=data('guards')
 assert full['core']['native_cases']==645120 and full['changed_recipe_abi_cases']==42 and full['actual_callback_cases']==128
 assert usb['direct_cases']==600 and usb['interleave_cases']==225 and usb['default_no_tag']==255 and usb['ordinary']==208 and usb['submit']==144 and usb['endpoints']==150
 assert dual['sweep']==750 and dual['previous_epoch']==113 and dual['guards']==42 and len(dual['loops'])==54
 assert guards['cases']==162 and boundary['cases']==120 and len(boundary['faults'])==9 and boundary['repeated_applied']==8
 assert data('rfstats84')['cases']==27 and data('gap')['W84']['cases']==120 and data('epochs')['W84']['cases']==60
 assert len(data('latch')['runs'])==8 and len(data('discriminator')['cases'])==9 and len(data('profiles'))==3
 for suite in ('unittest','FLASH-MOTION-LAB','DEEPSEEK-FRAME-LAB'):
  assert (LAB/(suite+'.log')).read_text().strip().endswith('OK')
 assert (LAB/'receiver-tests.txt').read_text(encoding='utf-8-sig').startswith('PASS R34') and (LAB/'wired-tests.txt').read_text(encoding='utf-8-sig').strip()=='PASS'
 verification={key:data(key) for key in ('full84-29','usb34','dual','boundary84','guards','rfstats84','epochs','gap','latch','profiles','discriminator')}
 report=dict(artifacts={},hardware_tested=False,automatic_flash=False,receiver_feedback_present=True,rf_phase_actuator_present=True,feedback_default=False,hardware_sof_capture=False,optical_exposure_verified=False,receiver_cpuapp_changed=False,receiver_layout=rlayout,mouse_allocations=b.allocations)
 with tempfile.TemporaryDirectory(dir=LAB) as d:
  tmp=Path(d)
  for role,im in [('mouse',mouse),('receiver_cpurad',rx),('receiver_cpuapp',None)]:
   fact=T.IMAGES[role];assert sha(fact.path)==fact.sha256;dest=tmp/fact.filename
   if role=='mouse':b.write(dest)
   elif im is None:shutil.copy2(fact.path,dest)
   else:dest.write_bytes(hid.render_image(im,fact))
   parsed=Image(dest);stock=Image(fact.path);assert parsed.mem==(im.mem if im is not None else stock.mem) and parsed.entry==stock.entry and parsed.mem.keys()==stock.mem.keys();report['artifacts'][role]=dict(file=fact.filename,sha256=sha(dest))
  assert report['artifacts']['receiver_cpuapp']==meta['artifacts']['receiver_cpuapp']
  packages={}
  for role,name,title in [('mouse','ORCUS-H20-W84-MOUSE-ONLY.exe','ORCUS-H20-W84 RF EXPERIMENT'),('receiver','CRYSTAL-8K-R34-RECEIVER-ONLY.exe','CRYSTAL-8K-R34 DUAL SOF EXPERIMENT')]:
   spec=dict(P.PACKAGES[role],name=name,title=title);orig,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']];report[role]=P._package(orig,P._sfx_prefix(orig.read_bytes()),spec,tmp,report,SEVEN,tmp);packages[name]=(tmp/name).read_bytes();assert digest(packages[name])==report[role]['sha256']
 panel={k:(LAB/k).read_bytes() for k in ('OrcusW84Diagnostics.exe','ReadW84.exe','ReadR34.exe','CrystalR34Dual.exe','README.md','wired-tests.txt','receiver-tests.txt')}
 pub=dict(panel,**packages,**{'verification.json':js(verification),'unittest.log':(LAB/'unittest.log').read_bytes()});report['files']={k:digest(v) for k,v in pub.items()};pub['manifest.json']=js(report)
 back={'RECOVERY.md':(LAB/'RECOVERY.md').read_bytes()}
 for role in ('mouse','receiver'):
  fname=meta[role]['file'];back[fname]=prev[fname];assert digest(back[fname])==meta[role]['sha256'];fname='STOCK-'+role+'.exe';back[fname]=back0[fname];assert digest(back[fname])==meta[role]['original_sha256']
 groups={'W84-R34-'+suffix:files for suffix,files in [('DIAGNOSTIC',pub),('PANEL',panel),('RECOVERY',back)]};assert all(not (rel/k).exists() for k in groups);summary=rel/'W84-R34-SHA256SUMS.txt';assert not summary.exists();allfiles={}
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