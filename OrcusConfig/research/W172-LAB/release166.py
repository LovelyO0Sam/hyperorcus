from firmware import *
import firmware87
from receiver37 import build37
from pair import hid
import shutil,hashlib
release=ROOT/'release'
def digest(data):return hashlib.sha256(data).hexdigest()
def load(n):return json.loads((LAB/n).read_text())
from pair import P,SEVEN
def package(files):
 reports={'artifacts':{},'automatic_flash':False,'hardware_tested':False}
 with tempfile.TemporaryDirectory(dir=LAB) as td:
  tmp=Path(td)
  for role,key in [('mouse','Mouse/W166-CPURAD.hex'),('receiver_cpurad','Receiver/R38-CPURAD.hex'),('receiver_cpuapp','Receiver/R38-CPUAPP-stock.hex')]:
   fact=T.IMAGES[role]
   (tmp/fact.filename).write_bytes(files[key])
   reports['artifacts'][role]=dict(file=fact.filename,sha256=digest(files[key]))
  for role,folder,name,title in [('mouse','Mouse','ORCUS-H20-W166-MOUSE-ONLY.exe','ORCUS-H20-W166 FIFO SYNC TEST'),('receiver','Receiver','CRYSTAL-8K-R38-RECEIVER-ONLY.exe','CRYSTAL-8K-R38 SOF BOUNDED EXPERIMENT')]:
   spec=dict(P.PACKAGES[role],name=name,title=title)
   src,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
   reports[role]=P._package(src,P._sfx_prefix(src.read_bytes()),spec,tmp,reports,SEVEN,tmp)
   files[folder+'/'+name]=(tmp/name).read_bytes()
   assert digest(files[folder+'/'+name])==reports[role]['sha256']
 files['Evidence/updaters.json']=json.dumps(reports,indent=2).encode()

def manual_stock(files):
 reports={'artifacts':{},'automatic_flash':False}
 with tempfile.TemporaryDirectory(dir=LAB) as td:
  tmp=Path(td)
  for role in ('mouse','receiver'):
   name='STOCK-'+role+'.exe'
   spec=dict(P.PACKAGES[role],name=name,title='ORCUS-H20-STOCK MOUSE MANUAL' if role=='mouse' else 'CRYSTAL-8K-STOCK RECEIVER MANUAL')
   src,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
   for key in spec['roles']:
    fact=T.IMAGES[key];assert sha(fact.path)==fact.sha256
    shutil.copyfile(fact.path,tmp/fact.filename)
    reports['artifacts'][key]=dict(file=fact.filename,sha256=fact.sha256)
   reports[role]=P._package(src,P._sfx_prefix(src.read_bytes()),spec,tmp,reports,SEVEN,tmp)
   files['Recovery/'+name]=(tmp/name).read_bytes()
 files['Evidence/stock-manual.json']=json.dumps(reports,indent=2).encode()

def main():
 assert __debug__
 tests=load('tests.json')
 assert len(tests['passed'])==29 and all(sha(LAB/(key+'.log'))==value for key,value in tests['passed'].items())
 assert tests['mouse']==sha(LAB/'W166.hex')==load('regression.json')['sha']==load('spi-regression.json')['candidate_hex_sha256']
 assert load('motion.json')['ordinary']==768 and load('verify111.json')['recovery']==112 and load('window.json')['blocked_then_recovered']==32
 assert load('usb.json')['usb']==[1536,8,20] and load('paired88.json')['sweep']==750 and load('boundary87.json')['cases']==180
 assert load('wired.json')['changed_recipe_abi_cases']==42 and load('factory_check.json')['total_transactions']==576
 for f in ('safety-tests.txt','wired-tests.txt','receiver-tests.txt','Factory/selftest.log'):
  assert (LAB/f).read_text('utf-8-sig').startswith('PASS')
 b,mouse=build()
 _,rx,layout=build37()
 old=json.loads((release/'W88-R38-DIAGNOSTIC/manifest.json').read_text())
 files={}
 for role,img,name in [('mouse',mouse,'Mouse/W166-CPURAD.hex'),('receiver_cpurad',rx,'Receiver/R38-CPURAD.hex'),('receiver_cpuapp',None,'Receiver/R38-CPUAPP-stock.hex')]:
  fact=T.IMAGES[role]
  assert sha(fact.path)==fact.sha256
  data=(LAB/'W166.hex').read_bytes() if role=='mouse' else hid.render_image(img,fact) if img else fact.path.read_bytes()
  if role!='mouse':assert digest(data)==old['artifacts'][role]['sha256']
  with tempfile.TemporaryDirectory(dir=LAB) as td:
   p=Path(td)/fact.filename;p.write_bytes(data);parsed=Image(p);stock=Image(fact.path)
   assert parsed.mem==(img.mem if img else stock.mem) and parsed.entry==stock.entry and parsed.mem.keys()==stock.mem.keys()
  files[name]=data
 assert load('stall.json')['release_and_next']==80 and sum(load('atk-phase.json')['completion'].values())==64
 assert 'PASS 96 consecutive faults 128 exact callbacks' in (LAB/'stress.log').read_text()
 assert load('retry.json')['length_discard']==240 and load('retry.json')['unresponsive_held']==4096
 assert len(load('atk-stop.json')['rows'])==24 and load('shadow.json')['stale_rejections']==10
 assert load('route166.json')['timer130_preserved'] and load('telemetry.json')['peripheral_writes']==0 and load('retry.json')['late_resume']
 assert list(map(len,load('atk-routes.json')['synthetic_handles']))==list(range(6))
 assert load('atk-channel.json')['cases']==1152 and load('conditions.json')['stock_mhz']==8
 assert load('wired.json')['legacy_rejections']==42 and load('telemetry.json')['bus_reads']==64
 assert load('route166.json')['guard_denials']==14 and not load('route166.json')['linked_to_W166']
 assert all(load('disappeared.json')[k]==20 for k in ('w165_wedged','w166_stopped_then_next','w166_end_then_next'))
 for f,h in [('W165-R38-EXPERIMENTAL/Mouse/ORCUS-H20-W165-MOUSE-ONLY.exe','b7fec7c3e5d19f4d471f934b264021c86dab6b6347e5f39e6bfca2a7a0b4fc83'),('W165-R38-EXPERIMENTAL/Mouse/W165-CPURAD.hex','9a2212617e7b2d352d21ea7e6c2f8dc8a52f7b4acb1de92ae9fcda0a27d911ee'),('W164-R38-EXPERIMENTAL/Mouse/ORCUS-H20-W164-MOUSE-ONLY.exe','ff27f00cdaa47591c8c86f0765d094cb097da8821c8908c10534272656fc09c5'),('W164-R38-EXPERIMENTAL/Mouse/W164-CPURAD.hex','b76aa37b7784e21c6caee6d2533e305a25daec6f9d5fe8d77842d547daa4cf7c'),('W163-R38-EXPERIMENTAL/Mouse/ORCUS-H20-W163-MOUSE-ONLY.exe','d7b5bff0782ec298b7b9b03afd405249f833d865ec7afd76826c2d3377aeac6f'),('W163-R38-EXPERIMENTAL/Mouse/W163-CPURAD.hex','6b9ab84177e3b461d0426de35c6d1d00d99bb08c0b250703230d77d7d8cb40e8'),('W162-R38-EXPERIMENTAL/Mouse/ORCUS-H20-W162-MOUSE-ONLY.exe','2bf7b34910a92c164b02ce464a994e6ae4aca2effdc91e64bd4a79a29e572760'),('W162-R38-EXPERIMENTAL/Mouse/W162-CPURAD.hex','6389312be25b4f99630ba695103215291d47a53e1b4ad11f80ac2b1bd08cc40a'),('W134-FIFO-WIRED/ORCUS-H20-W134-FIFO-MOUSE.exe','351544a2c213d2b4c9c719a487008cd76f7058fc6d5c37f4e5b39008b3fac745'),('W134-FIFO-WIRED/W134-RELEASE.hex','345e7f4c8359bb689df257109a282a0c5b4edbb2323d905c3e79ef5aeb606620'),('W88-R38-RECOVERY/STOCK-mouse.exe','bb2116c25eef415b22a2e9c5104b26c71b52c637d8933ae74a3f81c4a525059c'),('W88-R38-RECOVERY/STOCK-receiver.exe','7df3f49778a5bc0a0290b6686222636931570a3a5c85e0bfd246d40ff10f8a93')]:
  p=release/f;assert sha(p)==h;files['Recovery/'+p.name]=p.read_bytes()
 for f in ['OrcusW166Diagnostics.exe','CrystalR38Bounded.exe','ReadR38Bounded.exe','ReadW166.exe','Factory/OrcusFactory166.exe','Factory/OrcusFactory166.exe.config','Factory/ReadOnly.exe',*[str(p.relative_to(LAB)) for p in (LAB/'Factory').glob('*-mock.bin')]]:
  files['Panel/'+Path(f).name]=(LAB/f).read_bytes()
 assert len(load('atk-transfer.json')['rows'])==96 and load('overflow.json')['random_inputs']==7680
 package(files)
 manual_stock(files)
 for f in ['atk-channel.json','conditions.json','disappeared.json','atk-routes.json','route166.json','telemetry.json','retry.json','shadow.json','atk-stop.json','stress.log','stall.json','atk-phase.json','overflow.json','atk-transfer.json','tests.json','wired.json','gap.json','motion.json','spi-regression.json','usb.json','usb38.json','paired88.json','factory_check.json','verify111.json','integration71.json','boundary87.json','window.json','native-expiry.json','regression.json','sensor.json','disassembly.txt','combined.log','Factory/selftest.log','safety-tests.txt','receiver-tests.txt','wired-tests.txt']:
  files['Evidence/'+Path(f).name]=(LAB/f).read_bytes()
 files['README.md']=(LAB/'README.md').read_bytes()
 files['Recovery/README.md']=(LAB/'Recovery.md').read_bytes()
 files['manifest.json']=json.dumps(dict(mouse='W166',receiver='R38',baseline='W165',lost_end_rearm=True,stop_reprobe_period=128,stop_retry=48,hardware_frame_enabled=False,stable_recovery='W134',motion_watchdog=True,miss_threshold=32,hardware_tested=False,exposure_lock=False,sync_default=False,receiver_layout=layout,sha256={k:digest(v) for k,v in files.items()}),indent=2).encode()
 dst=release/'W166-R38-EXPERIMENTAL'
 assert not dst.exists()
 files['SHA256SUMS.txt']=''.join(digest(v)+'  '+k+'\n' for k,v in sorted(files.items())).encode()
 for f,data in files.items():
  p=dst/f;p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(data)
 assert all(sha(dst/f)==digest(data) for f,data in files.items()) and not list(dst.rglob('*.zip'))
 print('PASS',dst,len(files))
if __name__=='__main__':main()
