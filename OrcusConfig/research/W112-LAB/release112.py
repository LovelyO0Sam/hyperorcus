"""Package a previously verified offline W112 image using the existing OEM updater format.
Do not run the updater or access attached hardware."""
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
TITLE='ORCUS-H20-W112 HOTPATH WIRED'
def main():
 assert __debug__
 rel=ROOT/'release';d=rel/'W112-HOTPATH-WIRED';rec=rel/'W112-HOTPATH-RECOVERY';assert not d.exists() and not rec.exists()
 spi=get('spi-regression.json');usb=get('usb-regression.json');diag=get('diagnostic-regression.json')
 assert SCHEMA==0x0112 and spi['cases']==320 and spi['accepted_motion_lifecycles']==96 and spi['foreground_irq_interleavings']==36
 assert usb['queue_producer_cases']==2304 and usb['record_init_cases']==48 and usb['usb_lifecycles']==32 and usb['schema_patch']['changed_bytes']==1
 assert diag['valid']==64 and diag['detail_valid']==256 and diag['stock_spi_traces']==96 and diag['calibration']==47 and diag['cs']==7 and diag['recovery']==112 and diag['diagnostic_mmio_writes']==0
 assert (LAB/'host.log').read_text('utf-8-sig').startswith('PASS') and (LAB/'audit-test.log').read_text('utf-8-sig').startswith('PASS')
 assert 'Ran 124 tests' in (LAB/'unittest.log').read_text('utf-8-sig') and (LAB/'unittest.log').read_text('utf-8-sig').strip().endswith('OK')
 a,im=build()
 rep=dict(artifacts={},model_only=True,hardware_tested=False,automatic_flash=False,device_access=False,receiver_changed=False,sensorlock_verified=False,title=TITLE,scope='two pre-CS acquire loads + aligned ordinary USB private stack init; W112 GET schema change only',schema='0x0112',capture_enabled=False,authorization_confirmed=False,expected_release_hex='59caff9a5fdefc7620b4578dcc307af2d3485a1ed7728bb0442dfdce431e8d2e')
 with tempfile.TemporaryDirectory(dir=LAB) as td:
  tmp=Path(td);fact=T.IMAGES['mouse'];assert sha(fact.path)==fact.sha256
  file=tmp/fact.filename;a.write(file);parsed=Image(file);stock=Image(fact.path)
  assert parsed.mem==im.mem and parsed.entry==stock.entry and parsed.mem.keys()==stock.mem.keys()
  b,im2=build();again=tmp/'repeat.hex';b.write(again);assert sha(again)==sha(file)==rep['expected_release_hex']==usb['candidate_sha256']==spi['candidate_hex_sha256']==sha(LAB/'W112-RELEASE.hex')
  rep['artifacts']['mouse']=dict(file=file.name,sha256=sha(file))
  spec=dict(P.PACKAGES['mouse'],name='ORCUS-H20-W112-HOTPATH-MOUSE.exe',title=TITLE)
  original,=[x for x in (ROOT/'bin/stock').glob('*.exe') if sha(x)==spec['stock_sha256']]
  rep['mouse']=P._package(original,P._sfx_prefix(original.read_bytes()),spec,tmp,rep,SEVEN,tmp)
  package=(tmp/spec['name']).read_bytes();assert digest(package)==rep['mouse']['sha256']
  names=['README.md','Read112.exe','Read112.cs','firmware.py','checks64.py','verify111.py','verify112.py','spi_regression.py','lifecycle111.py','mock.bin','detail.bin','samples.bin','audit112.py','route_check.py','route-check.json','audit-test.log','host.log','unittest.log','release112.py','usb-regression.json','spi-regression.json','diagnostic-regression.json','W112-RELEASE.hex']
  pub={name:(LAB/name).read_bytes() for name in names};pub[spec['name']]=package;pub['verification.json']=js(dict(usb=usb,spi=spi,diag=diag))
  prev=folder(rel/'W108-PARTIAL-WIRED');meta=json.loads(prev['manifest.json'])
  fname=meta['mouse']['file'];old_sha='874db919082f921e309ada180d57e7eeca67d55e1537b242449b2a790a4d6762'
  assert digest(prev[fname])==meta['mouse']['sha256']==old_sha
  back={'RECOVERY.md':(LAB/'RECOVERY.md').read_bytes(),'STOCK-mouse.exe':original.read_bytes(),fname:prev[fname], 'Read108.exe':prev['Read108.exe'],'W108-manifest.json':prev['manifest.json']}
  backmeta=dict(known_rollback=dict(file=fname,sha256=old_sha,schema='0x0108'),manufacturer=dict(file='STOCK-mouse.exe',sha256=sha(original)),receiver_changed=False,auto_flash=False,readback_tool=dict(file='Read108.exe',sha256=digest(prev['Read108.exe'])),files={n:digest(x) for n,x in back.items()})
  back['manifest.json']=js(backmeta)
  rep['rollback']=dict(folder=rec.name,manifest_sha256=digest(back['manifest.json']),known_rollback=backmeta['known_rollback'],manufacturer=backmeta['manufacturer'])
  rep['host_readback']=dict(file='Read112.exe',sha256=digest(pub['Read112.exe']),schema='0x0112',offline_test_pass=True)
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
