from release166 import *
from pair import P,SEVEN
dst=release/'W166-R38-EXPERIMENTAL'
def verify():
 paths={p.relative_to(dst).as_posix():p for p in dst.rglob('*') if p.is_file()}
 sums=(dst/'SHA256SUMS.txt').read_text().splitlines()
 assert len(paths)==len(sums)+1 and all(sha(paths[line[66:]])==line[:64] for line in sums)
 assert not list(dst.rglob('*.zip'))
 meta=json.loads(paths['manifest.json'].read_text())
 assert meta['sha256']=={n:sha(p) for n,p in paths.items() if n not in ['SHA256SUMS.txt','manifest.json']}
 for n,p in paths.items():
  if p.suffix!='.exe' or n.startswith('Panel/'):continue
  role='mouse' if 'mouse' in p.name.lower() else 'receiver'
  spec=P.PACKAGES[role]
  names={*P.SUPPORT_FILES,*(T.IMAGES[k].filename for k in spec['roles'])}
  fs=P._payload(P._run(SEVEN,'x','-so',str(p),P.PAYLOAD,cwd=LAB),names)
  assert b'IsFactoryProduceMode =0' in fs[P.CONFIG].splitlines()
  for k in spec['roles']:
   fact=T.IMAGES[k]
   expected=fact.sha256 if 'STOCK-' in n else sha(dst/'Recovery/W165-CPURAD.hex') if 'W165' in n else sha(dst/'Recovery/W164-CPURAD.hex') if 'W164' in n else sha(dst/'Recovery/W163-CPURAD.hex') if 'W163' in n else sha(dst/'Recovery/W162-CPURAD.hex') if 'W162' in n else sha(dst/'Recovery/W134-RELEASE.hex') if 'W134' in n else json.loads(paths['Evidence/updaters.json'].read_text())['artifacts'][k]['sha256']
   assert digest(fs[fact.filename])==expected
  print(p.name,'PASS manual and payload')
 print('PASS',len(paths),'files')
if __name__=='__main__':verify()
