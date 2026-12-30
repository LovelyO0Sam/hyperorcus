"""Offline W112: keep gaps, never turn invalid slots into edges."""
import csv,struct,json,sys
from collections import Counter
def slots(w):
 out=[];reasons=Counter();edges=[];prev=None
 for i,x in enumerate(w):
  if x in (30,62):
   reasons["aperture" if x==30 else "counter_delta"]+=1
   out.append(None);prev=None;continue
  width=(x>>1)&15
  if width>8:raise ValueError("invalid slot")
  t=x>>5;level=x&1
  out.append((t,width,level))
  if prev is not None and prev[2]!=level:
   gap=(t-prev[0])%(1<<27)
   if gap+width<=(1<<26):
    edges.append(dict(slot=i,max_interval_us=gap+width+1,direction="rise" if level else "fall"))
  prev=(t,width,level)
 return out,dict(reasons),edges
def report(file):
 seen=set();windows=Counter();bad=Counter();edges=[];valid=0
 with open(file,encoding="utf-8-sig") as f:
  for row in csv.DictReader(f):
   page=int(row["page"])
   if row["raw"]=="A3":windows["rejected"]+=1;continue
   a=bytes.fromhex(row["raw"])
   assert len(a)==65 and a[0]==0 and a[1] in (2,161) and a[3:9]==bytes.fromhex("003a0196007a")
   assert a[13:17]==bytes([74+page,127,18,1]) and a[9:13] not in seen and a[9:13]!=bytes(4)
   seen.add(a[9:13])
   if page!=2:continue
   w=struct.unpack_from("<12I",a,17)
   s,r,e=slots(w);n=sum(x is not None for x in s);valid+=n
   windows["complete" if n==12 else "partial" if n else "empty"]+=1
   bad.update(r);edges.extend(e)
 return dict(file=file,windows=dict(windows),valid_slots=valid,invalid_slots=dict(bad),level_transition_intervals=edges,hardware_timestamp=False,exposure_verified=False)
def selftest():
 for i in range(12):
  for sentinel in (30,62):
   w=[((j*2)<<5)|((j< i)<<0)|4 for j in range(12)]
   w[i]=sentinel;s,r,e=slots(w)
   assert len(s)==12 and s[i] is None and len([x for x in s if x is not None])==11 and sum(r.values())==1
   assert not e
 for n in (30,62):
  assert len(slots([n]*12)[2])==0
 for n in (18,31,63,94):
  try:slots([n]*12)
  except ValueError:pass
  else:raise AssertionError(n)
 print("PASS 24 mixed gaps, 2 empty windows, 4 invalid codes")
if __name__=="__main__":
 if len(sys.argv)==2 and sys.argv[1]=="test":selftest()
 else:print(json.dumps([report(f) for f in sys.argv[1:]],indent=2))
