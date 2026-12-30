"""Offline only. Never launch a firmware updater."""
from firmware import *
from pair import P,SEVEN
from checks65 import verify
from telemetry import extra
from ring import ring
from sites import callsites
from bundle import checked,sha as digest
def js(d):return json.dumps(d,indent=2,sort_keys=True).encode()
def make():
 if not __debug__:raise RuntimeError()
 rel=ROOT/'release'
 def prior(name,pin):
  path=rel/('W64-R27-'+name+'.zip')
  assert sha(path)==pin
  return checked(path)
 old=prior('DIAGNOSTIC','8f583771cefc5a789fa006aa43147e630ac0f89b9b10f3127849a69c6995bd1f')
 orig=prior('RECOVERY','8224cc1e1c0262dc9e48ff14a122996aa09116157d90891b883fa4cd97d129a9')
 meta=json.loads(old['manifest.json'])
 gui=ROOT/'control-studio-w65-r27/test-output'
 b,im=build();tests,mock=verify(b,im)
 assert mock==(LAB/'mock.bin').read_bytes()
 assert (gui/'tests.txt').read_text(encoding='utf-8-sig').strip().endswith('PASS')
 assert (LAB/'unittest.log').read_text().strip().endswith('OK')
 assert json.loads((LAB/'w63check.log').read_bytes())['all_archives_verified']
 additional,raw=extra(b,im)
 assert raw==(LAB/'stats.bin').read_bytes()
 tests.update(additional,ring_cases=ring(b,im),matched_callers=callsites(im))
 assert (LAB/'segments.log').read_text().startswith('PASS:')
 assert (LAB/'segments.json').read_bytes()==(LAB.parent/'W64-CH3/bounds.json').read_bytes()
 with tempfile.TemporaryDirectory(dir=LAB) as d:
  tmp=Path(d);dest=tmp/T.IMAGES['mouse'].filename;b.write(dest);parsed=Image(dest)
  assert parsed.mem==im.mem and parsed.entry==b.image.entry and parsed.mem.keys()==b.image.mem.keys()
  report=dict(artifacts=dict(meta['artifacts'],mouse=dict(file=dest.name,sha256=sha(dest))),receiver=meta['receiver'],hardware_tested=False,automatic_flash=False,capture_enabled=False,sensorlock=False,allocations=b.allocations)
  spec=dict(P.PACKAGES['mouse'],name='ORCUS-H20-W65-MOUSE-ONLY.exe',title='ORCUS-H20-W65 PASSIVE DIAGNOSTICS')
  stock,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
  report['mouse']=P._package(stock,P._sfx_prefix(stock.read_bytes()),spec,tmp,report,SEVEN,tmp)
  mouse=(tmp/spec['name']).read_bytes()
 rx=report['receiver']['file'];assert digest(old[rx])==report['receiver']['sha256']
 with tempfile.TemporaryDirectory(dir=LAB) as d:
  tmp=Path(d)
  for source in (old,orig):
   dest=tmp/rx;dest.write_bytes(source[rx])
   names={*P.SUPPORT_FILES,*(T.IMAGES[k].filename for k in report['receiver']['images_in_order'])}
   content=P._payload(P._run(SEVEN,'x','-so',str(dest),P.PAYLOAD,cwd=tmp),names)
   for role in report['receiver']['images_in_order']:
    assert digest(content[T.IMAGES[role].filename])==report['artifacts'][role]['sha256']
 tests['both_R27_payload_pairs_verified']=True
 assert digest(mouse)==report['mouse']['sha256']
 panel={n:(LAB/n).read_bytes() for n in ('README.md','segments.json','synthetic.csv','segments.log')}
 panel.update({n:(gui/n).read_bytes() for n in ('OrcusW65Diagnostics.exe','tests.txt')})
 pub=dict(panel);pub.update({spec['name']:mouse,rx:old[rx],'verification.json':js(tests),'unittest.log':(LAB/'unittest.log').read_bytes()})
 report['files']={k:digest(v) for k,v in pub.items()}
 pub['manifest.json']=js(report)
 back={k:old[k] for k in (rx,'ORCUS-H20-W64-MOUSE-ONLY.exe','OrcusW64Diagnostics.exe')}
 assert digest(back[meta['mouse']['file']])==meta['mouse']['sha256']
 back['W64-README.md']=old['README.md']
 back['RECOVERY.md']=(LAB/'RECOVERY.md').read_bytes()
 for role in ('mouse','receiver'):
  name='STOCK-'+role+'.exe';back[name]=orig[name];assert digest(back[name])==meta[role]['original_sha256']
 def sums(files):return ''.join(digest(v)+'  '+k+'\n' for k,v in sorted(files.items())).encode()
 # Folder-only delivery. Preserve existing output and verify every written file.
 groups={'W65-R27-'+title:files for title,files in [('DIAGNOSTIC',pub),('RECOVERY',back),('PANEL',panel)]}
 assert all(not (rel/name).exists() and not (rel/(name+'.zip')).exists() for name in groups)
 summary=rel/'W65-R27-SHA256SUMS.txt'
 assert not summary.exists()
 all_files={}
 for name,files in groups.items():
  assert all(Path(k).name==k and k!='SHA256SUMS.txt' for k in files)
  folder=rel/name
  folder.mkdir(exist_ok=False)
  content=dict(files,**{'SHA256SUMS.txt':sums(files)})
  for filename,value in content.items():
   with (folder/filename).open('xb') as f:f.write(value)
   assert (folder/filename).read_bytes()==value
   all_files[name+'/'+filename]=value
  assert {p.name for p in folder.iterdir()}==set(content)
 with summary.open('xb') as f:f.write(sums(all_files))
 print(tests,report['artifacts']['mouse'])
if __name__=='__main__':make()


