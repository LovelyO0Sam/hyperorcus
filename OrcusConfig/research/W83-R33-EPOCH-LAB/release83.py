from pathlib import Path
import sys,json,tempfile,shutil
from firmware83 import *
from receiver33fast import build30 as build_receiver33
LAB=Path(__file__).resolve().parent
sys.path.append(str(LAB.parent/'W76-R29-WIRELESS-PLL-LAB'))
from release76 import digest,js,sums,folder
from pair import P,SEVEN,hid

def make():
 rel=ROOT/'release';prev=folder(rel/'W81-R31-DIAGNOSTIC');back0=folder(rel/'W81-R31-RECOVERY');meta=json.loads(prev['manifest.json']);b,mouse=build();_,rx,rlayout=build_receiver33()
 phase=json.loads((LAB/'phase83.json').read_text());full=json.loads((LAB/'full83-29.json').read_text());usb=json.loads((LAB/'usb33.json').read_text());reg=json.loads((LAB/'regression33.json').read_text());fast=json.loads((LAB/'fastproof.json').read_text());assert phase['cases']==12 and full['core']['native_cases']==645120 and full['changed_recipe_abi_cases']==42 and usb['usb_cases']==48 and usb['submit_cases']==144 and usb['endpoint_cases']==150 and reg['direct_cases']==600 and reg['interleave_cases']==225 and reg['motion_acks_no_tags']==255 and reg['host_cases']==10
 assert fast['mouse'][0]['instructions']==19 and fast['mouse'][3]['instructions']==8 and fast['receiver'][1]['observer_cpsid_instructions']==0
 assert (LAB/'unittest.log').read_text().strip().endswith('OK') and 'PASS 60 nonce/target parser rejects' in (LAB/'receiver-tests.txt').read_text(encoding='utf-8-sig') and (LAB/'wired-tests.txt').read_text(encoding='utf-8-sig').strip()=='PASS'
 gap=json.loads((LAB/'gap.json').read_text())
 assert gap['W83']['cases']==120 and gap['W83']['spi_to_callback']==6 and gap['usb_submit_R31_R33']==[43,41]
 for suite in ['FLASH-MOTION-LAB','DEEPSEEK-FRAME-LAB']:
  assert (LAB/(suite+'.log')).read_text().strip().endswith('OK')
 assert (LAB/'optical.log').read_text().startswith('PASS')
 epochs=json.loads((LAB/'epochs.json').read_text())
 radio=json.loads((LAB/'wireless.json').read_text())
 profiles=json.loads((LAB/'profiles.json').read_text())
 optical=json.loads((LAB/'discriminator.json').read_text())
 assert epochs['W83']['cases']==60 and epochs['R33']['samples_from_one_sof']==1
 assert len(radio['synthetic_loops'])==32 and sum(r['model_recovered'] for r in radio['legacy_thumb'])==113
 assert len(profiles)==3 and all(r['minimum_changed_registers']==5 for r in profiles)
 assert len(optical['cases'])==9 and optical['synthetic_only']
 report=dict(artifacts={},hardware_tested=False,automatic_flash=False,receiver_feedback_present=False,rf_phase_actuator_present=False,hardware_sof_capture=False,optical_exposure_verified=False,receiver_cpuapp_changed=False,receiver_layout=rlayout,mouse_allocations=b.allocations,fastproof=fast)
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
  for role,name,title in [('mouse','ORCUS-H20-W83-MOUSE-ONLY.exe','ORCUS-H20-W83 EPOCH GUARD'),('receiver','CRYSTAL-8K-R33-RECEIVER-ONLY.exe','CRYSTAL-8K-R33 SINGLE SAMPLE')]:
   spec=dict(P.PACKAGES[role],name=name,title=title);orig,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']];report[role]=P._package(orig,P._sfx_prefix(orig.read_bytes()),spec,tmp,report,SEVEN,tmp);packages[name]=(tmp/name).read_bytes();assert digest(packages[name])==report[role]['sha256']
 panel={k:(LAB/k).read_bytes() for k in ('OrcusW83Diagnostics.exe','ReadW83.exe','Read33.exe','CrystalR33Phase.exe','README.md','wired-tests.txt','receiver-tests.txt')}
 pub=dict(panel,**packages,**{'verification.json':js(dict(epochs=epochs,wireless_lab=radio,stock_profiles=profiles,optical_lab=optical,gap=gap,phase=phase,full=full,usb=usb,regression=reg,fast=fast)),'unittest.log':(LAB/'unittest.log').read_bytes()});report['files']={k:digest(v) for k,v in pub.items()};pub['manifest.json']=js(report)
 back={'RECOVERY.md':(LAB/'RECOVERY.md').read_bytes()}
 for role in ('mouse','receiver'):
  fname=meta[role]['file'];back[fname]=prev[fname];assert digest(back[fname])==meta[role]['sha256'];fname='STOCK-'+role+'.exe';back[fname]=back0[fname];assert digest(back[fname])==meta[role]['original_sha256']
 groups={'W83-R33-'+suffix:files for suffix,files in [('DIAGNOSTIC',pub),('PANEL',panel),('RECOVERY',back)]};assert all(not (rel/k).exists() for k in groups);summary=rel/'W83-R33-SHA256SUMS.txt';assert not summary.exists();allfiles={}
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