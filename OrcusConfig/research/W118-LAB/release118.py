"""Mouse-only W118 official local package, folder only; no hardware IO."""
from pathlib import Path
import sys,json,tempfile,hashlib,ctypes
k=ctypes.windll.kernel32;k.SetPriorityClass.argtypes=(ctypes.c_void_p,ctypes.c_uint);assert k.SetPriorityClass(ctypes.c_void_p(-1),0x4000)
from firmware import build,SCHEMA
from pair import P,S,T,Image,ROOT,SEVEN,sha
LAB=Path(__file__).resolve().parent
HEX_SHA='aed6ff05a38aa90441ea62708ed9e7b726d0ec97e3c713b7c01f79cbe04195e7'
W113_SHA='78f588d4780a3f8f0378079b4fffb200c4db71834b3ef9c4b36761fb12b97137'
OFF_SHA='ec2985bee20419ef44c8866ccdfc45f55ec5b85cace863eec46b5ee93315a994'
TITLE='ORCUS-H20-W118 BUTTON AUX WIRED'
def digest(b):return hashlib.sha256(b).hexdigest()
def js(v):return json.dumps(v,indent=2,sort_keys=True).encode()
def sums(d):return ''.join(digest(v)+'  '+p+'\n'for p,v in sorted(d.items())).encode()
def folder(p):
 d={f.name:f.read_bytes()for f in p.iterdir()if f.is_file()}
 assert d.pop('SHA256SUMS.txt')==sums(d)
 return d
def get(n):return json.loads((LAB/n).read_text(encoding='utf-8-sig'))
def main():
 assert __debug__ and SCHEMA==0x0118
 rel=ROOT/'release';d=rel/'W118-HOTPATH-QUEUE-WIRED';rec=rel/'W118-HOTPATH-QUEUE-RECOVERY'
 assert not d.exists()and not rec.exists()
 native=get('release-regression.json');spi=get('spi-regression.json');diag=get('diagnostic-regression.json')
 assert native['release_sha256']==HEX_SHA and native['base_sha256']==W113_SHA and native['changed_bytes_vs_original_W113']==21 and native['schema_byte_only_vs_offline']
 assert native['comparison']['cases']==1475 and native['comparison']['initializations']=={'0x23002ac6':24,'0x23002a58':2255}
 assert native['type3_cases']==2304 and native['control_routes']==8 and native['normal_USB_life']==32 and native['button_USB_life']==64 and native['aux_life']==320 and native['nested']==72
 assert native['motion_queue_cases']==512 and native['cancellation']=={'cases':48,'stale_callbacks':0,'reacquired_after_valid':48}
 assert spi['cases']==320 and spi['accepted_motion_lifecycles']==96 and spi['foreground_irq_interleavings']==36 and spi['ordinary_6B']['cs_to_start_both']==67
 assert diag['valid']==64 and diag['detail_valid']==256 and diag['stock_spi_traces']==96 and diag['calibration']==47 and diag['cs']==7 and diag['recovery']==112 and diag['diagnostic_mmio_writes']==0
 assert (LAB/'host.log').read_text('utf-8-sig').startswith('PASS') and '9 legacy schema rejections' in (LAB/'host.log').read_text('utf-8-sig')
 assert (LAB/'audit-test.log').read_text('utf-8-sig').startswith('PASS')
 assert 'Ran 124 tests' in (LAB/'unittest.log').read_text('utf-8-sig') and (LAB/'unittest.log').read_text('utf-8-sig').strip().endswith('OK')
 assert sha(LAB/'W118-RELEASE.hex')==HEX_SHA and sha(LAB/'W118-FROM-W113-OFFLINE.hex')==OFF_SHA
 base=LAB.parent/'W113-LAB'/'W113-RELEASE.hex';assert sha(base)==W113_SHA
 prior=Image(base);offline=Image(LAB/'W118-FROM-W113-OFFLINE.hex')
 a,im=build();changed={p for p in prior.mem if prior.mem[p]!=im.mem[p]}
 assert len(changed)==21 and changed<=set(range(0xe08b370,0xe08b37c))|set(range(0xe08b3de,0xe08b3ea))|{0xe08616e}
 assert {p for p in offline.mem if offline.mem[p]!=im.mem[p]}=={0xe08616e}
 assert offline.get(0xe08616c,4).hex()=='40f21310' and im.get(0xe08616c,4).hex()=='40f21810'
 w112=LAB.parent/'W112-LAB'/'W112-RELEASE.hex';assert sha(w112)=='59caff9a5fdefc7620b4578dcc307af2d3485a1ed7728bb0442dfdce431e8d2e'
 old=Image(w112);delta112={p for p in old.mem if old.mem[p]!=im.mem[p]}
 assert len(delta112)==43 and delta112<=changed|set(range(0xe07ef64,0xe07ef88))
 rep=dict(artifacts={},model_only=True,hardware_tested=False,automatic_flash=False,device_access=False,receiver_changed=False,sensorlock_verified=False,title=TITLE,scope='W113 cancellation guard plus exact W112 local-stack initialization port to button/status and auxiliary segmented report paths; unique W118 GET schema',schema='0x0118',base_W113_sha256=W113_SHA,expected_release_hex=HEX_SHA,offline_W118_W113_sha256=OFF_SHA,changed_bytes_vs_W113=len(changed),changed_bytes_vs_W112=len(delta112),W115_W116_included=False,exposure_actuation=False,queue_layout_changed=False,backlog_snapshot_included=False)
 with tempfile.TemporaryDirectory(dir=LAB)as td:
  tmp=Path(td);fact=T.IMAGES['mouse'];assert sha(fact.path)==fact.sha256
  file=tmp/fact.filename;a.write(file);parsed=Image(file);stock=Image(fact.path)
  assert parsed.mem==im.mem and parsed.entry==stock.entry and parsed.mem.keys()==stock.mem.keys()
  b,im2=build();again=tmp/'repeat.hex';b.write(again)
  assert sha(again)==sha(file)==HEX_SHA==native['release_sha256']==spi['candidate_hex_sha256'] and im2.mem==im.mem
  rep['artifacts']['mouse']=dict(file=file.name,sha256=sha(file))
  spec=dict(P.PACKAGES['mouse'],name='ORCUS-H20-W118-HOTPATH-QUEUE-MOUSE.exe',title=TITLE)
  original,=[x for x in (ROOT/'bin/stock').glob('*.exe') if sha(x)==spec['stock_sha256']]
  rep['mouse']=P._package(original,P._sfx_prefix(original.read_bytes()),spec,tmp,rep,SEVEN,tmp)
  package=(tmp/spec['name']).read_bytes();assert digest(package)==rep['mouse']['sha256']
  names=['README.md','REPORT.md','Read118.exe','Read118.cs','firmware.py','audit.py','lifecycle.py','motion_regression.py','release_regression.py','checks64.py','verify111.py','spi_regression.py','lifecycle111.py','mock.bin','detail.bin','samples.bin','audit118.py','route_check.py','route-check.json','audit-test.log','host.log','unittest.log','release118.py','regression.json','lifecycle.json','motion-lifecycle.json','release-regression.json','spi-regression.json','diagnostic-regression.json','W118-RELEASE.hex']
  pub={n:(LAB/n).read_bytes()for n in names};pub[spec['name']]=package;pub['verification.json']=js(dict(native=native,spi=spi,diag=diag))
  prev=folder(rel/'W112-HOTPATH-WIRED');meta=json.loads(prev['manifest.json']);fname=meta['mouse']['file']
  old_sha='63e3535d9ea326887cb8ca1caa0c71fa3500e070d9e248ca867b0db3232c6e33'
  assert digest(prev[fname])==meta['mouse']['sha256']==old_sha
  back={'RECOVERY.md':(LAB/'RECOVERY.md').read_bytes(),'STOCK-mouse.exe':original.read_bytes(),fname:prev[fname],'Read112.exe':prev['Read112.exe'],'W112-manifest.json':prev['manifest.json']}
  backmeta=dict(known_rollback=dict(file=fname,sha256=old_sha,schema='0x0112',previously_installed=True),manufacturer=dict(file='STOCK-mouse.exe',sha256=sha(original)),receiver_changed=False,auto_flash=False,readback_tool=dict(file='Read112.exe',sha256=digest(prev['Read112.exe'])),files={n:digest(x)for n,x in back.items()})
  back['manifest.json']=js(backmeta)
  rep['rollback']=dict(folder=rec.name,manifest_sha256=digest(back['manifest.json']),known_rollback=backmeta['known_rollback'],manufacturer=backmeta['manufacturer'])
  rep['host_readback']=dict(file='Read118.exe',sha256=digest(pub['Read118.exe']),schema='0x0118',offline_test_pass=True)
  rep['files']={n:digest(x)for n,x in pub.items()};pub['manifest.json']=js(rep)
  for dest,items in ((d,pub),(rec,back)):
   dest.mkdir()
   for n,v in dict(items,**{'SHA256SUMS.txt':sums(items)}).items():
    assert Path(n).name==n
    with (dest/n).open('xb')as f:f.write(v)
    assert (dest/n).read_bytes()==v
   assert folder(dest)==items
  print(json.dumps({n:rep[n]for n in ('title','mouse','artifacts','host_readback','rollback','changed_bytes_vs_W113','changed_bytes_vs_W112')},indent=2))
if __name__=='__main__':main()
