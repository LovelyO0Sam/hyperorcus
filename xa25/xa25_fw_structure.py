"""Read-only structure/boundary analysis of the public XA25 v2.02 firmware package."""
import collections, hashlib, math, zlib, struct, re
from pathlib import Path
d=Path(r'D:\code\xa25\xa25v0202.fw').read_bytes()
n=len(d)
def ent(x):
    c=collections.Counter(x);m=len(x)
    return -sum((v/m)*math.log2(v/m) for v in c.values())
def chi2(x):
    c=collections.Counter(x);m=len(x);e=m/256
    return sum((c.get(i,0)-e)**2/e for i in range(256))
print('size',n,hex(n),'sha256',hashlib.sha256(d).hexdigest())
print('divisible: /8=%s /16=%s /32=%s /64=%s /256=%s'%(n/8,n/16,n/32,n/64,n/256))
print('global ent %.5f chi2 %.2f (expect 255 +/- %.1f)'%(ent(d),chi2(d),math.sqrt(2*255)))
for W in (64,128,256,512,1024):
    ws=[ent(d[i:i+W]) for i in range(0,n,W)]
    cs=[chi2(d[i:i+W]) for i in range(0,n,W)]
    print('W=%4d windows=%3d ent min=%.4f max=%.4f mean=%.4f | chi2 min=%.0f max=%.0f'%
          (W,len(ws),min(ws),max(ws),sum(ws)/len(ws),min(cs),max(cs)))
print('\nlast 8 windows of 256B:')
for i in range(n-256*8,n,256):
    if i>=0: print('  0x%05x ent=%.4f chi2=%.0f'%(i,ent(d[i:i+256]),chi2(d[i:i+256])))
print('\n8-byte column stats (report framing / block-cipher indicator):')
for c in range(8):
    col=d[c::8]
    print('  col%d len=%d ent=%.4f chi2=%.1f mode=%s'%(c,len(col),ent(col),chi2(col),
        collections.Counter(col).most_common(3)))
print('\n16-byte aligned duplicate blocks:',len(set(d[i:i+16] for i in range(0,n-15,16))),'of',n//16)
print('longest repeated substring (any offset, >=8B) via 8B hash:')
seen={};best=(0,0,0);dup=0
for i in range(n-8):
    k=d[i:i+8]
    if k in seen:
        dup+=1
        j=seen[k]
        l=8
        while i+l<n and d[j+l]==d[i+l]: l+=1
        if l>best[0]: best=(l,j,i)
    seen[k]=i
print('  8B-prefix duplicates',dup,'longest match',best)
print('\nautocorrelation (fraction equal bytes at lag):')
for lag in (1,2,4,8,16,32,64,128,256,512,1024,2048,4096,8192,16384):
    eq=sum(1 for i in range(0,n-lag,3) if d[i]==d[i+lag]); m=len(range(0,n-lag,3))
    print('  lag %5d eq=%.5f'%(lag,eq/m))
print('\nfirst 64:',d[:64].hex(' '))
print('last 64 :',d[-64:].hex(' '))
print('printable runs>=6:',[(hex(m.start()),m.group()[:60]) for m in re.finditer(rb'[ -~]{6,}',d)][:20])
