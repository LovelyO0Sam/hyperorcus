from pathlib import Path
import sys,json,tempfile,shutil
from firmware87 import *
from receiver37 import build37 as build_receiver
LAB=Path(__file__).resolve().parent
sys.path.append(str(LAB.parent/'W76-R29-WIRELESS-PLL-LAB'))
from release76 import digest,js,sums,folder
from pair import P,SEVEN,hid
def make():
 rel=ROOT/'release';prev=folder(rel/'W81-R31-DIAGNOSTIC');back0=folder(rel/'W81-R31-RECOVERY');last=folder(rel/'W87-R37-DIAGNOSTIC');meta=json.loads(prev['manifest.json']);lastmeta=json.loads(last['manifest.json'])
 b,mouse=build();_,rx,layout=build_receiver()
 def data(n):return json.loads((LAB/(n+'.json')).read_text())
 full=data('full87-29');usb=data('usb38');paired=data('paired88');exp=data('native-expiry')
 assert full['core']['native_cases']==645120 and full['changed_recipe_abi_cases']==42 and full['actual_callback_cases']==128
 assert usb['direct_cases']==600 and usb['interleave_cases']==225 and usb['stock_reads']==6 and usb['bad_clock_rearm_required'] and usb['default_no_tag']==255 and usb['ordinary']==208 and usb['submit']==144 and usb['endpoints']==150
 assert paired['sweep']==750 and len(paired['loops'])==96 and paired['guards']==10
 assert exp['arm_phase_cases']==512 and exp['invalid_gap_cases']==72 and exp['max_sof_slots']==256 and exp['default_no_tag']==512 and exp['code_layout']['sizes']==[90,22,94,88,78]
 assert data('boundary87')['cases']==180 and len(data('boundary87')['faults'])==9 and data('boundary87')['repeated_applied']==8
 assert data('guards')['cases']==162 and data('rfstats87')['cases']==27
 assert data('previous-abi')['cases']==560 and data('previous-fastpath')['old']==10 and data('previous-fastpath')['new']==9
 assert (LAB/'unittest.log').read_text().strip().endswith('OK')
 assert (LAB/'receiver-tests.txt').read_text(encoding='utf-8-sig').startswith('PASS R38')
 assert (LAB/'wired-tests.txt').read_text(encoding='utf-8-sig').strip()=='PASS'
 assert 'PASS 13 bounded lease' in (LAB/'safety-tests.txt').read_text(encoding='utf-8-sig')
 verification={n:data(n) for n in ('full87-29','usb38','paired88','native-expiry','boundary87','guards','directions','rfstats87','gap','epochs','latch','profiles','review-results','previous-fastpath','previous-abi','previous-lease-model')}
 report=dict(artifacts={},model_only=True,hardware_tested=False,automatic_flash=False,auto_tin_active=False,hardware_in_capture=False,gate_enabled=False,raw_sensor_capture=False,per_frame_motion_verified=False,receiver_feedback_present=True,feedback_default=False,rf_phase_actuator_present=True,receiver_cpuapp_changed=False,hardware_sof_capture=False,optical_exposure_verified=False,receiver_layout=layout,mouse_allocations=b.allocations,device_lease=dict(expiry="next low8 SOF wrap or invalid SOF or 255 samples",max_sof=256,independent_watchdog=False,nominal_max_us=32000))
 with tempfile.TemporaryDirectory(dir=LAB) as d:
  tmp=Path(d)
  for role,im in [('mouse',mouse),('receiver_cpurad',rx),('receiver_cpuapp',None)]:
   fact=T.IMAGES[role];assert sha(fact.path)==fact.sha256;dest=tmp/fact.filename
   if role=='mouse':b.write(dest)
   elif im is None:shutil.copy2(fact.path,dest)
   else:dest.write_bytes(hid.render_image(im,fact))
   parsed=Image(dest);stock=Image(fact.path);assert parsed.mem==(im.mem if im is not None else stock.mem) and parsed.entry==stock.entry and parsed.mem.keys()==stock.mem.keys()
   report['artifacts'][role]=dict(file=fact.filename,sha256=sha(dest))
  assert report['artifacts']['receiver_cpuapp']==meta['artifacts']['receiver_cpuapp']
  packages={}
  for role,name,title in [('mouse','ORCUS-H20-W88-MOUSE-ONLY.exe','ORCUS-H20-W88 RF FAST EXPERIMENT'),('receiver','CRYSTAL-8K-R38-RECEIVER-ONLY.exe','CRYSTAL-8K-R38 SOF BOUNDED EXPERIMENT')]:
   spec=dict(P.PACKAGES[role],name=name,title=title);orig,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
   report[role]=P._package(orig,P._sfx_prefix(orig.read_bytes()),spec,tmp,report,SEVEN,tmp);packages[name]=(tmp/name).read_bytes();assert digest(packages[name])==report[role]['sha256']
 panel={k:(LAB/k).read_bytes() for k in ('OrcusW88Diagnostics.exe','ReadW88.exe','CrystalR38Bounded.exe','ReadR38Bounded.exe','BoundedLease.cs','SafeCheck.cs','R37W87.cs','raw_stream.py','raw_packets.py','gate_tin.py','latch.py','review.py','test_review.py','PURESYNC.md','NEW-REFERENCES.md','README.md','wired-tests.txt','receiver-tests.txt','safety-tests.txt')}
 pub=dict(panel,**packages,**{'verification.json':js(verification),'unittest.log':(LAB/'unittest.log').read_bytes()});report['files']={k:digest(v) for k,v in pub.items()};pub['manifest.json']=js(report)
 back={'RECOVERY.md':(LAB/'RECOVERY.md').read_bytes()}
 for role in ('mouse','receiver'):
  fname=meta[role]['file'];back[fname]=prev[fname];assert digest(back[fname])==meta[role]['sha256']
  fname=lastmeta[role]['file'];back[fname]=last[fname];assert digest(back[fname])==lastmeta[role]['sha256']
  fname='STOCK-'+role+'.exe';back[fname]=back0[fname];assert digest(back[fname])==meta[role]['original_sha256']
 groups={'W88-R38-'+suffix:files for suffix,files in [('DIAGNOSTIC',pub),('PANEL',panel),('RECOVERY',back)]}
 assert all(not (rel/k).exists() for k in groups);summary=rel/'W88-R38-SHA256SUMS.txt';assert not summary.exists();allfiles={}
 for dirname,files in groups.items():
  target=rel/dirname;target.mkdir()
  for k,v in dict(files,**{'SHA256SUMS.txt':sums(files)}).items():
   assert Path(k).name==k
   with (target/k).open('xb') as f:f.write(v)
   assert (target/k).read_bytes()==v;allfiles[dirname+'/'+k]=v
  assert folder(target)==files
 with summary.open('xb') as f:f.write(sums(allfiles))
 print(report['mouse'],report['receiver'],report['artifacts'])
 return report
if __name__=='__main__':make()