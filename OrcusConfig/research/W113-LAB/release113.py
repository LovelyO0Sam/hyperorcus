"""W113 standalone cancellation repair installer packaging.
No hardware access. Never execute the updater."""
from pathlib import Path
import sys,json,tempfile,hashlib,ctypes
k=ctypes.windll.kernel32;k.SetPriorityClass.argtypes=(ctypes.c_void_p,ctypes.c_uint);assert k.SetPriorityClass(ctypes.c_void_p(-1),0x4000)
from firmware import build,SCHEMA
from pair import P,S,T,Image,ROOT,SEVEN,sha
LAB=Path(__file__).resolve().parent
def digest(b):return hashlib.sha256(b).hexdigest()
def js(v):return json.dumps(v,indent=2,sort_keys=True).encode()
def sums(d):return ''.join(digest(v)+'  '+p+'\n' for p,v in sorted(d.items())).encode()
def folder(p):
 d={f.name:f.read_bytes() for f in p.iterdir() if f.is_file()}
 assert d.pop('SHA256SUMS.txt')==sums(d);return d
def get(n):return json.loads((LAB/n).read_text(encoding='utf-8-sig'))
TITLE='ORCUS-H20-W113 QUEUE CANCEL WIRED'
def main():
 assert __debug__
 rel=ROOT/'release';d=rel/'W113-QUEUE-CANCEL-WIRED';rec=rel/'W113-QUEUE-CANCEL-RECOVERY';assert not d.exists() and not rec.exists()
 native=get('regression.json');spi=get('spi-regression.json');usb=get('usb-regression.json');diag=get('diagnostic-regression.json')
 assert SCHEMA==0x0113 and native['normal_queue_cases']==512 and native['old']['stale_callbacks']==48 and native['new']['stale_callbacks']==0 and native['new']['reacquired_after_valid']==48 and native['schema_patch']['changed_bytes']==1
 assert native['patch']['changed_bytes']==22 and native['patch']['queue_layout_unchanged']
 assert spi['cases']==320 and spi['accepted_motion_lifecycles']==96 and spi['foreground_irq_interleavings']==36
 assert usb['native_queue_cases']==2304 and usb['unchanged_control_routes']==8 and usb['lifecycles']==32
 assert diag['valid']==64 and diag['detail_valid']==256 and diag['stock_spi_traces']==96 and diag['calibration']==47 and diag['cs']==7 and diag['recovery']==112 and diag['diagnostic_mmio_writes']==0
 assert (LAB/'host.log').read_text('utf-8-sig').startswith('PASS') and '6 legacy schema rejections' in (LAB/'host.log').read_text('utf-8-sig')
 assert (LAB/'audit-test.log').read_text('utf-8-sig').startswith('PASS')
 assert 'Ran 124 tests' in (LAB/'unittest.log').read_text('utf-8-sig') and (LAB/'unittest.log').read_text('utf-8-sig').strip().endswith('OK')
 a,im=build()
 rep=dict(artifacts={},model_only=True,hardware_tested=False,automatic_flash=False,device_access=False,receiver_changed=False,sensorlock_verified=False,title=TITLE,scope='ignore failed/canceled original motion queue get; nominal path unchanged; W113 GET schema',schema='0x0113',capture_enabled=False,authorization_confirmed=False,queue_layout_changed=False,backlog_snapshot_included=False,expected_release_hex='78f588d4780a3f8f0378079b4fffb200c4db71834b3ef9c4b36761fb12b97137')
 with tempfile.TemporaryDirectory(dir=LAB) as td:
  tmp=Path(td);fact=T.IMAGES['mouse'];assert sha(fact.path)==fact.sha256
  file=tmp/fact.filename;a.write(file);parsed=Image(file);stock=Image(fact.path)
  assert parsed.mem==im.mem and parsed.entry==stock.entry and parsed.mem.keys()==stock.mem.keys()
  b,im2=build();again=tmp/'repeat.hex';b.write(again);assert sha(again)==sha(file)==rep['expected_release_hex']==native['candidate_sha256']==spi['candidate_hex_sha256']==sha(LAB/'W113-RELEASE.hex')
  rep['artifacts']['mouse']=dict(file=file.name,sha256=sha(file))
  spec=dict(P.PACKAGES['mouse'],name='ORCUS-H20-W113-QUEUE-CANCEL-MOUSE.exe',title=TITLE)
  original,=[x for x in (ROOT/'bin/stock').glob('*.exe') if sha(x)==spec['stock_sha256']]
  rep['mouse']=P._package(original,P._sfx_prefix(original.read_bytes()),spec,tmp,rep,SEVEN,tmp)
  package=(tmp/spec['name']).read_bytes();assert digest(package)==rep['mouse']['sha256']
  names=['README.md','Read113.exe','Read113.cs','firmware.py','checks64.py','verify111.py','verify113.py','spi_regression.py','lifecycle111.py','mock.bin','detail.bin','samples.bin','audit113.py','route_check.py','route-check.json','audit-test.log','host.log','unittest.log','release113.py','regression.json','usb-regression.json','spi-regression.json','diagnostic-regression.json','W113-RELEASE.hex']
  pub={name:(LAB/name).read_bytes() for name in names};pub[spec['name']]=package;pub['verification.json']=js(dict(native=native,usb=usb,spi=spi,diag=diag))
  prev=folder(rel/'W112-HOTPATH-WIRED');meta=json.loads(prev['manifest.json'])
  fname=meta['mouse']['file'];old_sha='63e3535d9ea326887cb8ca1caa0c71fa3500e070d9e248ca867b0db3232c6e33'
  assert digest(prev[fname])==meta['mouse']['sha256']==old_sha
  back={'RECOVERY.md':(LAB/'RECOVERY.md').read_bytes(),'STOCK-mouse.exe':original.read_bytes(),fname:prev[fname], 'Read112.exe':prev['Read112.exe'],'W112-manifest.json':prev['manifest.json']}
  backmeta=dict(known_rollback=dict(file=fname,sha256=old_sha,schema='0x0112'),manufacturer=dict(file='STOCK-mouse.exe',sha256=sha(original)),receiver_changed=False,auto_flash=False,readback_tool=dict(file='Read112.exe',sha256=digest(prev['Read112.exe'])),files={n:digest(x) for n,x in back.items()})
  back['manifest.json']=js(backmeta)
  rep['rollback']=dict(folder=rec.name,manifest_sha256=digest(back['manifest.json']),known_rollback=backmeta['known_rollback'],manufacturer=backmeta['manufacturer'])
  rep['host_readback']=dict(file='Read113.exe',sha256=digest(pub['Read113.exe']),schema='0x0113',offline_test_pass=True)
  rep['files']={n:digest(x) for n,x in pub.items()};pub['manifest.json']=js(rep)
  for dest,items in ((d,pub),(rec,back)):
   dest.mkdir()
   for n,v in dict(items,**{'SHA256SUMS.txt':sums(items)}).items():
    assert Path(n).name==n
    with (dest/n).open('xb') as f:f.write(v)
    assert (dest/n).read_bytes()==v
   assert folder(dest)==items
  print(json.dumps({n:rep[n] for n in ('title','mouse','artifacts','host_readback','rollback')},indent=2))
if __name__=='__main__':main()
