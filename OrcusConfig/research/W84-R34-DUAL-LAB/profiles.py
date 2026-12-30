import sys,json
sys.path.insert(0,'../DEEPSEEK-FRAME-LAB')
from sensor_stock_audit import S,T,Image,READ_STUBS,sha256,EXPECTED_SHA
path=T.IMAGES['mouse'].path
assert sha256(path)==EXPECTED_SHA
im=Image(path)
def stream(mode,v,rd):
 return [(e['op'],e['page'],e['reg'],e.get('value')) for e in S.run(im,S.DISPATCH,args=(mode,v),rd_value=rd)]
from pathlib import Path
import itertools
from collections import defaultdict
def compare(stub):
 entries={f'm{mode}v{v}':stream(mode,v,stub) for mode in range(1,9) for v in range(4)}
 for i,addr in enumerate(S.RECIPES.FLASH_RECIPES):
  entries[f'flash{i}']=[(e['op'],e['page'],e['reg'],e.get('value')) for e in S.run(im,addr,rd_value=stub)]
 profiles={}
 for name,trace in entries.items():
  regs=defaultdict(list)
  for op,page,reg,value in trace:
   if reg!=127:regs[f'{page:02X}:{reg:02X}'].append([op,value])
  if '07:42' in regs:profiles[name]=dict(regs)
 pairs=[]
 for a,b in itertools.combinations(profiles,2):
  x,y=profiles[a],profiles[b]
  if x['07:42']==y['07:42']:continue
  changes={k:[x.get(k),y.get(k)] for k in sorted(x.keys()|y.keys()) if x.get(k)!=y.get(k)}
  pairs.append(dict(a=a,b=b,changes=changes))
 minimum=min(len(p['changes']) for p in pairs)
 assert minimum>1
 return dict(read_stub=stub,profiles=len(profiles),pairs=len(pairs),minimum_changed_registers=minimum,
   common=sorted(set.intersection(*(set(p['changes']) for p in pairs))),
   closest=[p for p in pairs if len(p['changes'])==minimum])
out=[compare(rd) for rd in READ_STUBS]
Path('profiles.json').write_text(json.dumps(out,indent=2))
for p in out:print({k:v for k,v in p.items() if k!='closest'},p['closest'][0])
