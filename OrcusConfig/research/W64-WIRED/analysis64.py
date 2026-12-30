from pathlib import Path
import csv,struct,sys,itertools,json,collections,zipfile,hashlib
from datetime import datetime
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'W64-READONLY'))
from firmware import *
sys.path.insert(0,str(base.parent/'W63-CAPTURE-FOLLOWUP'))
import route
from collector import Collector,MOD
def wired():
 nonces=set(); times=[];windows=[];pins=[];metadata=set();files={}
 for p in sorted(base.glob('20261227-03*.csv')):
  rows=list(csv.DictReader(p.open()))
  files[p.name]=[len(rows),sha(p)]
  for row in rows:
   a=bytes.fromhex(row['report_hex'])
   assert len(a)==65 and a[:9]==bytes.fromhex('00a100003a01960064') and a[13:17]==bytes.fromhex('47644001')
   assert a[9:13]!=bytes(4) and a[9:13] not in nonces
   nonces.add(a[9:13])
   w=struct.unpack('<12I',a[17:]);metadata.add(w[3:])
   t=((w[1]&0xfffff)<<32)|w[0]
   dt=(w[2]-w[0])%2**32
   assert dt<=8 and w[1]>>21==0
   times.append(t);windows.append(dt);pins.append(w[1]>>20)
 assert len(metadata)==1
 meta=metadata.pop()
 gaps=[b-a for a,b in itertools.pairwise(times)]
 assert min(gaps)>0
 return dict(files=files,valid=len(times),brackets_us=dict(collections.Counter(windows)),levels=dict(collections.Counter(pins)),metadata=list(map(hex,meta)),GRTC_first_last=[times[0],times[-1]],min_gap_us=min(gaps),max_gap_us=max(gaps),unique_mod125=len(set(t%125 for t in times))),meta
def paths(meta):
 _,_,d0,d2,cc,_,gi,gp,d4=meta
 assert d0&d2==9 and cc==0x6080
 mask=(d0,d2,d4,63,255,255)
 # Use only the observed DPPI masks in ALLOC. Other route.path words are synthetic.
 out=[]
 from resource_replay import ALLOC,FREE,GPIO,GRTC_DOMAIN,DST,OK,MASKS
 with Arm(route.im,layout=S.LAYOUT) as c:
  for k in range(16):
   for a,v in zip(MASKS,(d4,d2&k,d0)):c.put32(a,v)
   r=c.run(ALLOC,GPIO,GRTC_DOMAIN,DST)
   if r==OK:
    ch=c.byte(DST);out.append([d2&k,ch]);assert c.run(FREE,GPIO,GRTC_DOMAIN,ch)==OK
   else:out.append([d2&k,None])
   assert tuple(c.u32(a) for a in MASKS)==(d4,d2&k,d0)
 for n in (7,13,14):
  p=route.path(0x5f99c000+4*n,mask=mask)
  assert not p['residual'] and p['setup']==[('0x5f934180','0x80000003'),(hex(0x5f99c080+n*4),'0x80000003')]
 return sorted(set(map(tuple,out))),[i for i in range(8) if gi>>i&1]
def scripts():
 b,im=build()
 with tempfile.TemporaryDirectory(dir=base) as d:
  dest=Path(d)/T.IMAGES['mouse'].filename;b.write(dest)
  with zipfile.ZipFile(ROOT/'release/W64-R27-DIAGNOSTIC.zip') as z:
   assert sha(dest)==json.loads(z.read('manifest.json'))['artifacts']['mouse']['sha256']
 variants=[]
 for rd in (0,165,255):
  records={}
  for i,j in itertools.product(range(1,9),range(1,4)):
   seq=[(e['page'],e['reg'],e['value']) for e in S.run(im,S.DISPATCH,rd_value=rd,args=(i,j)) if e['op']=='write']
   q=[k for k,(p,r,v) in enumerate(seq) if (p,r)==(7,66)]
   if not q:continue
   assert len(q)==1
   k=q[0];assert (7,64,65) in seq[:k] and (7,64,64) in seq[k+1:]
   records[i,j]=seq
  pairs=[]
  for (a,x),(b,y) in itertools.combinations(records.items(),2):
   def val(s):return next(v for p,r,v in s if (p,r)==(7,66))
   if val(x)==val(y):continue
   assert [z for z in x if z[:2]!=(7,66)]!=[z for z in y if z[:2]!=(7,66)]
   if len(x)==len(y) and all(l[:2]==r[:2] for l,r in zip(x,y)):
    pairs.append([(len([1 for l,r in zip(x,y) if l!=r])),a,b,[(f'{l[0]:02X}:{l[1]:02X}',l[2],r[2]) for l,r in zip(x,y) if l!=r]])
  variants.append(dict(rd=rd,count=len(records),closest=min(pairs),groups=dict(collections.Counter(val(x) for x in records.values()))))
 return variants
if __name__=='__main__':
 if not __debug__:raise RuntimeError()
 data,meta=wired();print(data)
 d=dict(real=data,offline_routes=paths(meta),offline_0742=scripts());print(d['offline_routes'],d['offline_0742'])
 (base/'results.json').write_text(json.dumps(d,indent=2))
