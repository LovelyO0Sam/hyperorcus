from r28_v2 import *
from pair import P,SEVEN,hid
import tempfile,shutil,hashlib
def digest(b):return hashlib.sha256(b).hexdigest()
def js(v):return json.dumps(v,indent=2,sort_keys=True).encode()
def sums(d):return ''.join(digest(v)+'  '+k+'\n' for k,v in sorted(d.items())).encode()
def folder(path):
 d={p.name:p.read_bytes() for p in path.iterdir() if p.is_file()}
 assert d.pop('SHA256SUMS.txt')==sums(d)
 return d
def make():
 rel=ROOT/'release';prev=folder(rel/'W75-R27-DIAGNOSTIC');back0=folder(rel/'W75-R27-RECOVERY')
 meta=json.loads(prev['manifest.json']);old,new,layout=build_r28()
 tests=json.loads((HERE/'full28.json').read_text());assert tests['actual_native_ack_samples']==255 and tests['ordinary_acknowledged']==208 and tests['usb_head']['direct_cases']==600 and tests['usb_head']['interleave_cases']==225
 assert (HERE/'unittest.log').read_text().strip().endswith('OK')
 panel=ROOT/'control-studio-r28';assert (panel/'tests.txt').read_text(encoding='utf-8-sig').strip().endswith('PASS R28 nonce/wire/phase bounds')
 report=dict(mouse=meta['mouse'],artifacts=dict(meta['artifacts']),hardware_tested=False,automatic_flash=False,rf_diagnostic_default_enabled=False,rf_phase_actuator_enabled=False,hardware_sof_capture=False,optical_exposure_verified=False,rx_diagnostic_budget=255,rx_48bit_time_rejection=True,mouse_changed=False,receiver_cpuapp_changed=False,layout=layout)
 with tempfile.TemporaryDirectory(dir=HERE) as d:
  tmp=Path(d)
  for role in ('receiver_cpuapp','receiver_cpurad'):
   fact=T.IMAGES[role];dest=tmp/fact.filename
   assert sha(fact.path)==fact.sha256
   if role=='receiver_cpuapp':shutil.copy2(fact.path,dest)
   else:dest.write_bytes(hid.render_image(new,fact))
   parsed=Image(dest);stock=Image(fact.path)
   assert parsed.mem==(new.mem if role=='receiver_cpurad' else stock.mem) and parsed.entry==stock.entry and parsed.mem.keys()==stock.mem.keys()
   report['artifacts'][role]=dict(file=fact.filename,sha256=sha(dest))
  assert report['artifacts']['receiver_cpuapp']==meta['artifacts']['receiver_cpuapp']
  spec=dict(P.PACKAGES['receiver'],name='CRYSTAL-8K-R28-RECEIVER-ONLY.exe',title='CRYSTAL-8K-R28 LOCAL PHASE DIAGNOSTIC')
  stock,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
  report['receiver']=P._package(stock,P._sfx_prefix(stock.read_bytes()),spec,tmp,report,SEVEN,tmp)
  fw=(tmp/spec['name']).read_bytes();assert digest(fw)==report['receiver']['sha256']
 mouse_name=meta['mouse']['file'];rx_old=meta['receiver']['file']
 assert digest(prev[mouse_name])==meta['mouse']['sha256'] and digest(prev[rx_old])==meta['receiver']['sha256']
 # Exact rollback payloads also checked against original vendor and R27.
 assert digest(back0['STOCK-receiver.exe'])==meta['receiver']['original_sha256']
 panel_files={'CrystalR28Diagnosis.exe':(panel/'CrystalR28Diagnosis.exe').read_bytes(),'ReadR28.exe':(panel/'ReadR28.exe').read_bytes(),'tests.txt':(panel/'tests.txt').read_bytes(),'README.md':(HERE/'README.md').read_bytes()}
 pub=dict(panel_files,**{spec['name']:fw,mouse_name:prev[mouse_name],'OrcusW75Diagnostics.exe':prev['OrcusW75Diagnostics.exe'],'verification.json':js(tests),'unittest.log':(HERE/'unittest.log').read_bytes()})
 report['files']={k:digest(v) for k,v in pub.items()};pub['manifest.json']=js(report)
 back={rx_old:prev[rx_old],mouse_name:prev[mouse_name],'STOCK-receiver.exe':back0['STOCK-receiver.exe'],'STOCK-mouse.exe':back0['STOCK-mouse.exe'],'RECOVERY.md':(HERE/'RECOVERY.md').read_bytes()}
 groups={'W75-R28-'+suffix:files for suffix,files in [('DIAGNOSTIC',pub),('PANEL',panel_files),('RECOVERY',back)]}
 assert all(not (rel/k).exists() for k in groups)
 summary=rel/'W75-R28-SHA256SUMS.txt';assert not summary.exists()
 allfiles={}
 for name,files in groups.items():
  target=rel/name;target.mkdir()
  for k,v in dict(files,**{'SHA256SUMS.txt':sums(files)}).items():
   assert Path(k).name==k
   with (target/k).open('xb') as f:f.write(v)
   assert (target/k).read_bytes()==v;allfiles[name+'/'+k]=v
  assert folder(target)==files
 with summary.open('xb') as f:f.write(sums(allfiles))
 print(report['receiver'],report['artifacts'])
if __name__=='__main__':make()
