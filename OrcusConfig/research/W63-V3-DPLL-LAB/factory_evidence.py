"""Trace support for a board resource grant back to the original SFX/HEX only."""
from pair import *
import re,configparser
def check():
 packages={}
 for role,spec in P.PACKAGES.items():
  stock,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
  P._sfx_prefix(stock.read_bytes())
  listing=P._run(SEVEN,'l','-ba',str(stock),cwd=HERE).decode().splitlines()
  assert sorted(row.split()[-1] for row in listing if row.strip())==sorted([P.PAYLOAD,P.UPDATER])
  raw=P._run(SEVEN,'x','-so',str(stock),P.PAYLOAD,cwd=HERE)
  names=[T.IMAGES[k].filename for k in spec['roles']]
  files=P._payload(raw,{*P.SUPPORT_FILES,*names})
  P._config(files[P.CONFIG],spec,manual=False)
  cfg=configparser.ConfigParser(interpolation=None);cfg.read_string(files[P.CONFIG].decode('ascii'))
  nordic=cfg['Nordic']
  for k in spec['roles']:
   fact=T.IMAGES[k];assert fact.path.read_bytes()==files[fact.filename] and sha(fact.path)==fact.sha256
  packages[role]=dict(stock_sha256=sha(stock),pid=nordic['NewPID'],slots=[nordic[k] for k in ('FWFile','FWFile2','FWFile3','FWFile4')],payload=sorted(files))
 im=Image(T.IMAGES['mouse'].path);blob=im.get(im.base,im.end-im.base)
 # Positive control: the same scan must see the known receiver CPUAPP vector.
 def app_vectors(image):
  # Search every word-aligned pair for the same APP stack range as receiver.
  data=image.get(image.base,image.end-image.base);out=[]
  for off in range(0,len(data)-7,4):
   sp,reset=struct.unpack_from('<II',data,off)
   if sp%8==0 and 0x2f000000<=sp<0x2f200000 and reset&1 and image.base<=reset<image.end:
    out.append(hex(image.base+off))
  return out
 ref=Image(T.IMAGES['receiver_cpuapp'].path)
 assert hex(ref.base) in app_vectors(ref)
 literals={}
 for name,base in dict(GPIOTE130=0x5f934000,DPPIC130=0x5f922000,DPPIC132=0x5f991000,GRTC=0x5f99c000,IPCT130=0x5f921000,SECDOMBELLBOARD=0x5f099000).items():
  literals[name]=[hex(im.base+i) for i in range(0,len(blob)-3,4) if base<=struct.unpack_from('<I',blob,i)[0]<base+4096]
 tags={s.decode():hex(im.base+blob.index(s)) for s in (b'ipc-3-12',b'ipc-1-3',b'ipc_to_sysctrl')}
 assert im.u32(0xe089b7c)==0x5f938000 and im.u32(0xe089b88)==0x5f934000
 return dict(packages=packages,mouse_range=[hex(im.base),hex(im.end)],app_vector_heuristic=app_vectors(im),
             positive_control=hex(ref.base),ipc_strings=tags,aligned_literal_sites=literals,
             separate_mouse_cpuapp_in_package=False,spu_grant_proven=False,
             note='IPC names and pointers do not prove active endpoints, channel ownership or absence of other installed firmware.')
if __name__=='__main__':print(json.dumps(check(),indent=2))
