from audit107 import *
def detail(file):
 res=report(file); pairs=Counter();flips=[];gaps=Counter()
 with open(file,encoding='utf-8-sig') as f:
  for r in csv.DictReader(f):
   if r['page']!='2' or r['raw']=='A3':continue
   w=struct.unpack_from('<12I',bytes.fromhex(r['raw']),17)
   for a,b in zip(w,w[1:]):
    t=((b>>5)-(a>>5))%(1<<27)
    width=t+((b>>1)&15)
    gaps[t]+=1
    pairs[(a&1,b&1)]+=1
    if (a^b)&1:flips.append(dict(utc=r['utc'],direction='fall' if a&1 else 'rise',max_span_us=width+1))
 return dict(file=file,accepted_windows=len(res['windows']),reject=res['rejected'],samples=len(res['windows'])*12,low=res['low_samples'],adjacent_spacing_us=gaps,changes=flips,adjacent_pairs={str(k):v for k,v in pairs.items()},hardware_timestamp=False)
if __name__=='__main__':print(json.dumps([detail(f) for f in sys.argv[1:]],indent=2))
