from firmware import *
from checks65 import verify
from fixture66 import fixture
from ring import ring
from sites import callsites
from pair import P,SEVEN
from bundle import sha as digest
import legacy_telemetry as lt
import spi_end_replay66 as replay
from itertools import product
def js(d):return json.dumps(d,indent=2,sort_keys=True).encode()
def folder(path):
 d={p.name:p.read_bytes() for p in path.iterdir() if p.is_file()}
 sums=d.pop('SHA256SUMS.txt')
 assert sums==sums_for(d)
 return d
def sums_for(d):return ''.join(digest(v)+'  '+k+'\n' for k,v in sorted(d.items())).encode()
def make():
 rel=ROOT/'release'
 old=folder(rel/'W65-R27-DIAGNOSTIC');orig=folder(rel/'W65-R27-RECOVERY')
 meta=json.loads(old['manifest.json'])
 b,im=build()
 # Native source replay + stock configuration/GET, queue, allocation and SPI intent.
 tests,mock=verify(b,im)
 assert mock==(LAB/'mock.bin').read_bytes()
 assert fixture(b,im)==(LAB/'stats.bin').read_bytes()
 cases=sampled=0
 for args in product((0,1),(0,1),(0,1),(0,1),(0,63,64,127),(0,1),(0,1),(0,1)):
  sampled+=replay.case(b,im,*args);cases+=1
 lt.b=b
 tests.update(spi_end_cases=cases,sampled_cases=sampled,alloc_cases=lt.alloc_test(im),spi_cases=lt.spi_test(im),ring_cases=ring(b,im),matched_callers=callsites(im))
 gui=ROOT/'control-studio-w66-r27/test-output'
 assert (gui/'tests.txt').read_text(encoding='utf-8-sig').strip().endswith('PASS')
 assert (LAB/'unittest.log').read_text().strip().endswith('OK')
 with tempfile.TemporaryDirectory(dir=LAB) as d:
  tmp=Path(d);dest=tmp/T.IMAGES['mouse'].filename;b.write(dest);parsed=Image(dest)
  assert parsed.mem==im.mem and parsed.entry==b.image.entry
  report=dict(artifacts=dict(meta['artifacts'],mouse=dict(file=dest.name,sha256=sha(dest))),receiver=meta['receiver'],hardware_tested=False,automatic_flash=False,capture_enabled=False,sensorlock=False,allocations=b.allocations)
  spec=dict(P.PACKAGES['mouse'],name='ORCUS-H20-W66-MOUSE-ONLY.exe',title='ORCUS-H20-W66 PASSIVE SPI END DIAGNOSTICS')
  stock,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
  report['mouse']=P._package(stock,P._sfx_prefix(stock.read_bytes()),spec,tmp,report,SEVEN,tmp)
  mouse=(tmp/spec['name']).read_bytes()
 rx=report['receiver']['file'];assert digest(old[rx])==report['receiver']['sha256']==digest(orig[rx])
 with tempfile.TemporaryDirectory(dir=LAB) as d:
  tmp=Path(d);dest=tmp/rx;dest.write_bytes(old[rx])
  names={*P.SUPPORT_FILES,*(T.IMAGES[k].filename for k in report['receiver']['images_in_order'])}
  data=P._payload(P._run(SEVEN,'x','-so',str(dest),P.PAYLOAD,cwd=tmp),names)
  for role in report['receiver']['images_in_order']:assert digest(data[T.IMAGES[role].filename])==report['artifacts'][role]['sha256']
 tests['R27_payload_verified']=True
 assert digest(mouse)==report['mouse']['sha256']
 panel={'README.md':(LAB/'README.md').read_bytes(),'OrcusW66Diagnostics.exe':(gui/'OrcusW66Diagnostics.exe').read_bytes(),'tests.txt':(gui/'tests.txt').read_bytes(),'synthetic.csv':old['synthetic.csv'],'segments.json':old['segments.json']}
 pub=dict(panel,**{spec['name']:mouse,rx:old[rx],'verification.json':js(tests),'unittest.log':(LAB/'unittest.log').read_bytes()})
 report['files']={k:digest(v) for k,v in pub.items()};pub['manifest.json']=js(report)
 back={k:old[k] for k in (rx,'ORCUS-H20-W65-MOUSE-ONLY.exe','OrcusW65Diagnostics.exe')}
 assert digest(back[meta['mouse']['file']])==meta['mouse']['sha256']
 back['W65-README.md']=old['README.md'];back['RECOVERY.md']=(LAB/'RECOVERY.md').read_bytes()
 for role in ('mouse','receiver'):
  name='STOCK-'+role+'.exe';back[name]=orig[name];assert digest(back[name])==meta[role]['original_sha256']
 groups={'W66-R27-'+title:files for title,files in [('DIAGNOSTIC',pub),('PANEL',panel),('RECOVERY',back)]}
 assert all(not (rel/name).exists() for name in groups)
 summary=rel/'W66-R27-SHA256SUMS.txt';assert not summary.exists()
 all_files={}
 for name,files in groups.items():
  target=rel/name;target.mkdir()
  content=dict(files,**{'SHA256SUMS.txt':sums_for(files)})
  for f,v in content.items():
   assert Path(f).name==f
   with (target/f).open('xb') as o:o.write(v)
   assert (target/f).read_bytes()==v
   all_files[name+'/'+f]=v
  assert folder(target)==files
 with summary.open('xb') as f:f.write(sums_for(all_files))
 print(tests,report['artifacts']['mouse'])
if __name__=='__main__':make()
