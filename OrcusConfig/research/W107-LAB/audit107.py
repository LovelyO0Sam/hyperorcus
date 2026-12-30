"""Offline decoder. No HID. Reject stale or malformed input."""
import struct,csv,json,sys
from collections import Counter
def report(file):
 out=dict(file=file,grants_verified=False,exposure_verified=False)
 seen=set();counts=Counter();brackets=Counter();wires=[];windows=[];resources=[];reject=0
 with open(file,encoding='utf-8-sig') as f:
  for row in csv.DictReader(f):
   p=int(row['page']);assert p in (0,1,2)
   if row['raw']=='A3':reject+=1;continue
   a=bytes.fromhex(row['raw'])
   assert len(a)==65 and a[0]==0 and a[1] in (2,161) and a[3:9]==bytes.fromhex('003a0196007a') and a[13:17]==bytes([71+p,127,7,1])
   assert a[9:13] not in seen and a[9:13]!=bytes(4)
   seen.add(a[9:13]);counts[p]+=1
   w=struct.unpack_from('<12I',a,17)
   if p==0:
    assert (w[2]-w[0])%2**32<=8 and w[1]>>21==0
    resources.append([hex(x) for x in w[3:]])
   if p==1:
    wires.append(dict(raw=[hex(x) for x in w],enable_bit3=[(x>>3)&1 for x in w[:2]],channel2_both_enabled=all(x&4 for x in w[:2]),endpoints_match=w[2:4]==(0x80000002,0x80000002),gpiote=[dict(channel=i+5,mode=x&3,port=(x>>9)&15,pin=(x>>4)&31,polarity=(x>>16)&3) for i,x in enumerate(w[4:7])]))
   if p==2:
    assert all((x>>1)&15<=8 for x in w)
    t=[x>>5 for x in w];pins=[x&1 for x in w]
    brackets.update((x>>1)&15 for x in w)
    span=(t[-1]-t[0])%(1<<27)+((w[-1]>>1)&15)
    windows.append(dict(low=pins.count(0),span_us=span,changes=sum(x!=y for x,y in zip(pins,pins[1:]))))
 out.update(accepted=dict(counts),rejected=reject,resources=resources,hardware=wires,aperture_us=dict(brackets),windows=windows,low_samples=sum(x['low'] for x in windows),sample_changes=sum(x['changes'] for x in windows))
 return out
if __name__=='__main__':
 if not __debug__:raise RuntimeError()
 print(json.dumps([report(x) for x in sys.argv[1:]],indent=2))
