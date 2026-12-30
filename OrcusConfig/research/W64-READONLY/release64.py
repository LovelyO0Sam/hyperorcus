"""Offline only. Never launch a firmware updater."""
from firmware import *
from pair import P,SEVEN
from checks64 import verify
from bundle import checked,sha as digest
import zipfile,segments
def js(d):return json.dumps(d,indent=2,sort_keys=True).encode()
def make():
 if not __debug__:raise RuntimeError()
 rel=ROOT/'release'
 pin={'V3-DPLL-STUDIO':'e356892f0ec944db42970c62ba8c488ccbfd67466b6b04657ec6c1d30293347d','RECOVERY':'716609043a21e3b21d686eb579ffa602f61ab37bcbef60ee26b01720dcea4998','V3-DPLL-LAB':'acd9858912623e2ec12de8b3b8f07c1a0a52a167398473083ed7e77c249aa5bd'}
 def prior(k):
  p=rel/('W63-R27-'+k+'.zip');assert sha(p)==pin[k];return checked(p)
 old=prior('V3-DPLL-STUDIO');orig=prior('RECOVERY');prior('V3-DPLL-LAB')
 meta=json.loads(old['manifest.json'])
 gui=ROOT/'control-studio-w64-r27/test-output'
 b,im=build();tests,mock=verify(b,im)
 assert mock==(LAB/'mock.bin').read_bytes()
 assert (gui/'tests.txt').read_text(encoding='utf-8-sig').strip().endswith('PASS')
 assert (LAB/'unittest.log').read_text().strip().endswith('OK')
 assert json.loads((LAB/'w63check.log').read_bytes())['all_archives_verified']
 assert json.loads(json.dumps(segments.run()))==json.loads((LAB/'segments.json').read_bytes())
 with tempfile.TemporaryDirectory(dir=LAB) as d:
  tmp=Path(d);dest=tmp/T.IMAGES['mouse'].filename;b.write(dest);parsed=Image(dest)
  assert parsed.mem==im.mem and parsed.entry==b.image.entry and parsed.mem.keys()==b.image.mem.keys()
  report=dict(artifacts=dict(meta['artifacts'],mouse=dict(file=dest.name,sha256=sha(dest))),receiver=meta['receiver'],hardware_tested=False,automatic_flash=False,capture_enabled=False,sensorlock=False,allocations=b.allocations)
  spec=dict(P.PACKAGES['mouse'],name='ORCUS-H20-W64-MOUSE-ONLY.exe',title='ORCUS-H20-W64 READ ONLY DIAGNOSTICS')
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
 panel={n:(LAB/n).read_bytes() for n in ('README.md','segments.json','synthetic.csv')}
 panel.update({n:(gui/n).read_bytes() for n in ('OrcusW64Diagnostics.exe','tests.txt')})
 pub=dict(panel);pub.update({spec['name']:mouse,rx:old[rx],'verification.json':js(tests),'unittest.log':(LAB/'unittest.log').read_bytes()})
 report['files']={k:digest(v) for k,v in pub.items()}
 pub['manifest.json']=js(report)
 back={k:old[k] for k in (rx,'ORCUS-H20-W63-MOUSE-ONLY.exe','OrcusCtrlStudioW63.exe','W63-Control.exe')}
 back['RECOVERY.md']=(LAB/'RECOVERY.md').read_bytes()
 for role in ('mouse','receiver'):
  name='STOCK-'+role+'.exe';back[name]=orig[name];assert digest(back[name])==meta[role]['original_sha256']
 def sums(files):return ''.join(digest(v)+'  '+k+'\n' for k,v in sorted(files.items())).encode()
 blobs={}
 with tempfile.TemporaryDirectory(dir=LAB) as d:
  for title,files in [('DIAGNOSTIC',pub),('RECOVERY',back),('PANEL',panel)]:
   path=Path(d)/('W64-R27-'+title+'.zip')
   with zipfile.ZipFile(path,'x',zipfile.ZIP_DEFLATED) as z:
    for name,v in files.items():z.writestr(name,v)
    z.writestr('SHA256SUMS.txt',sums(files))
   assert checked(path)==files
   blobs[path.name]=path.read_bytes()
 blobs['W64-R27-SHA256SUMS.txt']=sums(blobs)
 assert not any((rel/n).exists() for n in blobs)
 for n,v in blobs.items():
  with (rel/n).open('xb') as f:f.write(v)
  assert (rel/n).read_bytes()==v
  if n.endswith('.zip'):checked(rel/n)
 print(tests,report['artifacts']['mouse'])
if __name__=='__main__':make()


