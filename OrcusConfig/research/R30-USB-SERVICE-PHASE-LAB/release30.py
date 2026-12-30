from pathlib import Path
import sys,struct,json,tempfile,hashlib,shutil
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'W76-R29-WIRELESS-PLL-LAB'))
from receiver30 import *
from release76 import digest,js,sums,folder
HERE=Path(__file__).resolve().parent

def make():
 rel=ROOT/'release';prev=folder(rel/'W80-R29-DIAGNOSTIC');back0=folder(rel/'W80-R29-RECOVERY');meta=json.loads(prev['manifest.json']);old,rx,layout=build30()
 usb=json.loads((HERE/'usb30.json').read_text());reg=json.loads((HERE/'regression30.json').read_text());assert usb['usb_cases']==48 and usb['submit_cases']==144 and usb['endpoint_cases']==150 and usb['peripheral_writes']==0 and reg['direct_cases']==600 and reg['interleave_cases']==225 and reg['host_cases']==10 and reg['motion_acks_no_tags']==255
 assert 'PASS 60 nonce/target parser rejects' in (HERE/'host-tests.txt').read_text(encoding='utf-8-sig') and (HERE/'unittest.log').read_text().strip().endswith('OK')
 report=dict(artifacts=dict(meta['artifacts']),hardware_tested=False,automatic_flash=False,mouse_unchanged=True,receiver_feedback_default_enabled=False,receiver_feedback_present=False,hardware_sof_capture=False,optical_exposure_verified=False,max_samples_per_trial=63,receiver_cpuapp_changed=False,receiver_layout=layout,mouse=meta['mouse'])
 with tempfile.TemporaryDirectory(dir=HERE) as d:
  tmp=Path(d)
  for role,im in [('receiver_cpurad',rx),('receiver_cpuapp',None)]:
   fact=T.IMAGES[role];assert sha(fact.path)==fact.sha256;dest=tmp/fact.filename
   if im is None:shutil.copy2(fact.path,dest)
   else:dest.write_bytes(hid.render_image(im,fact))
   parsed=Image(dest);stock=Image(fact.path);assert parsed.mem==(im.mem if im is not None else stock.mem) and parsed.entry==stock.entry and parsed.mem.keys()==stock.mem.keys();report['artifacts'][role]=dict(file=fact.filename,sha256=sha(dest))
  assert report['artifacts']['receiver_cpuapp']==meta['artifacts']['receiver_cpuapp']
  name='CRYSTAL-8K-R30-RECEIVER-ONLY.exe';spec=dict(P.PACKAGES['receiver'],name=name,title='CRYSTAL-8K-R30 USB SERVICE PHASE');orig,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']];report['receiver']=P._package(orig,P._sfx_prefix(orig.read_bytes()),spec,tmp,report,SEVEN,tmp);package=(tmp/name).read_bytes();assert digest(package)==report['receiver']['sha256']
 mn=meta['mouse']['file'];assert digest(prev[mn])==meta['mouse']['sha256']
 panel={k:(HERE/k).read_bytes() for k in ('Read30.exe','CrystalR30Phase.exe','README.md','host-tests.txt')};panel['OrcusW80Diagnostics.exe']=prev['OrcusW80Diagnostics.exe'];panel['ReadW80.exe']=prev['ReadW80.exe']
 pub=dict(panel,**{name:package,mn:prev[mn],'verification.json':js(dict(usb=usb,regression=reg)),'unittest.log':(HERE/'unittest.log').read_bytes()});report['files']={k:digest(v) for k,v in pub.items()};pub['manifest.json']=js(report)
 back={'RECOVERY.md':(HERE/'RECOVERY.md').read_bytes()}
 for role in ('mouse','receiver'):
  fname=meta[role]['file'];back[fname]=prev[fname];assert digest(back[fname])==meta[role]['sha256'];fname='STOCK-'+role+'.exe';back[fname]=back0[fname];assert digest(back[fname])==meta[role]['original_sha256']
 groups={'W80-R30-'+suffix:files for suffix,files in [('DIAGNOSTIC',pub),('PANEL',panel),('RECOVERY',back)]};assert all(not (rel/k).exists() for k in groups);summary=rel/'W80-R30-SHA256SUMS.txt';assert not summary.exists();allfiles={}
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