"""Offline full ordered script comparison, including duplicate writes."""
from pathlib import Path
import sys,json,itertools,collections
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'DEEPSEEK-FRAME-LAB'))
from sensor_stock_audit import S,T,Image,sha256,EXPECTED_SHA,READ_STUBS
assert __debug__
paths=[T.IMAGES['mouse'].path,here.parent/'W112-LAB/W112-RELEASE.hex',here.parent/'W118-LAB/W118-RELEASE.hex']
assert list(map(sha256,paths))==[EXPECTED_SHA,'59caff9a5fdefc7620b4578dcc307af2d3485a1ed7728bb0442dfdce431e8d2e','aed6ff05a38aa90441ea62708ed9e7b726d0ec97e3c713b7c01f79cbe04195e7']
images=list(map(Image,paths))
entries=[('startup',S.STARTUP,())]+[(f'recipe{i}',addr,())for i,addr in enumerate(S.RECIPES.FLASH_RECIPES)]+[(f'm{m}v{v}',S.DISPATCH,(m,v))for m in range(1,9)for v in range(4)]
groups={stub:{} for stub in READ_STUBS}
for name,addr,args in entries:
 for stub in READ_STUBS:
  runs=[S.run(img,addr,rd_value=stub,args=args) for img in images]
  assert runs[1]==runs[2]
  def payload(run):return [(e["op"],e["page"],e["reg"],e.get("value"))for e in run]
  assert payload(runs[0])==payload(runs[1])
  if not runs[0]:continue
  events=[(e['op'],e['page'],e['reg'],e.get('value'))for e in runs[0]]
  groups[stub][name]=events
assert all(len(g)==28 for g in groups.values())
def writes(t):
 d=collections.defaultdict(list)
 for op,p,r,v in t:
  if op=='write' and r!=127:d[f'{p:02x}:{r:02x}'].append(v)
 return d
def compare(data,key):
 rows=[]
 for a,b in itertools.combinations(data,2):
  x,y=writes(data[a]),writes(data[b])
  if not x.get(key) or not y.get(key) or x[key]==y[key]:continue
  diff=sorted(k for k in x.keys()|y.keys() if x.get(k)!=y.get(k))
  same_order=[e for e in data[a] if e[1:3]!=(7,66)]==[e for e in data[b] if e[1:3]!=(7,66)]
  rows.append(dict(a=a,b=b,changes=diff,n=len(diff),same_except_0742=same_order))
 return sorted(rows,key=lambda r:r['n'])
report=dict(sha256=list(map(sha256,paths)),offline=True,nonempty_per_image=sum(map(len,groups.values())),groups={})
for stub,data in groups.items():
 pairs=compare(data,'07:42')
 item=dict(distinct_sequences=len(set(tuple(v)for v in data.values())),cross_value_pairs=len(pairs),isolated=sum(p['same_except_0742']for p in pairs),minimum_changed_keys=pairs[0]['n'])
 print(stub,item,pairs[0])
 report['groups'][stub]=dict(item,pairs=pairs)
(here/'scripts.json').write_text(json.dumps(report,indent=2))
