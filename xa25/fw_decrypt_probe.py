"""Offline probe: is the repeated 1KB block a self-contained XOR/ADD pad that yields plaintext?"""
import collections, hashlib, math, zlib, struct
from pathlib import Path

D=Path(r'D:\code\xa25\egg_fw')
FS=['EL1_133.bin','EL1_135.bin','EL1_137.bin','EL1_140.bin','EL1_142.bin','EL1_143.bin',
    'OP1_140.bin','OP1_142.bin','OP1_143.bin']

def ent(d):
    c=collections.Counter(d); n=len(d)
    return -sum((v/n)*math.log2(v/n) for v in c.values())

def score(p):
    # firmware-ness heuristic: compressibility + 0x00/0xff fraction + entropy
    return (len(zlib.compress(p[:16384],6))/16384, (p[:16384].count(0)+p[:16384].count(255))/16384, ent(p[:16384]))

for fn in FS[:1] + FS[3:4] + FS[6:7]:
    d=(D/fn).read_bytes()
    c=collections.Counter(d[i:i+1024] for i in range(0,len(d),1024))
    B,nrep=c.most_common(1)[0]
    starts=[i for i in range(0,len(d),1024) if d[i:i+1024]==B]
    print('\n'+'='*90)
    print(fn,'B sha',hashlib.sha256(B).hexdigest()[:16],'reps',nrep,'first at 0x%x'%starts[0])
    print('B head48:',B[:48].hex(' '))
    print('B entropy %.4f, 0x00=%d 0xff=%d, distinct bytes=%d'%(ent(B),B.count(0),B.count(255),len(set(B))))
    # candidate pad variants
    variants = {'B': B, 'B^FF': bytes(x^0xff for x in B)}
    for vn,V in variants.items():
        best=[]
        for ph in range(1024):
            p=bytes(d[i]^V[(i+ph)&1023] for i in range(0,16384))
            best.append((score(p),ph,p))
        best.sort(key=lambda x:(x[0][0], -x[0][1]))
        for s,ph,p in best[:3]:
            print('  XOR pad=%-5s best phase=%4d  zlibratio=%.4f nullfrac=%.4f ent=%.4f head=%s' %
                  (vn,ph,s[0],s[1],s[2],p[:32].hex(' ')))
        # worst (most plaintext-like = lowest compress ratio)
        print('    global phase0: zlibratio=%.4f nullfrac=%.4f ent=%.4f' % score(bytes(d[i]^V[i&1023] for i in range(0,16384))))
    # ADD/SUB variant
    for vn,op in (('ADD', lambda a,b:(a+b)&255), ('SUB', lambda a,b:(a-b)&255)):
        p=bytes(op(d[i],B[i&1023]) for i in range(0,16384))
        print('  %s pad=B: zlibratio=%.4f nullfrac=%.4f ent=%.4f head=%s' % ((vn,)+score(p)+(p[:16].hex(' '),)))
    # Is the *whole* 1KB-repeated region itself a keystream that XORs with something? check B vs d[0:1024]
    x=bytes(a^b for a,b in zip(d[:1024],B))
    print('  d[0:1024]^B : zlibratio=%.4f nullfrac=%.4f ent=%.4f head=%s' % (score(x)+(x[:32].hex(' '),)))

# Where exactly do EL1_140 and OP1_140 agree?
a=(D/'EL1_140.bin').read_bytes(); b=(D/'OP1_140.bin').read_bytes()
diff=[i for i in range(len(a)) if a[i]!=b[i]]
print('\n'+'='*90)
print('EL1_140 vs OP1_140: differing bytes',len(diff),'min',hex(min(diff)),'max',hex(max(diff)))
# contiguous identical runs
runs=[]; s=0
for i in range(1,len(a)+1):
    if i==len(a) or (a[i]==b[i]) != (a[s]==b[s]):
        runs.append((s,i,a[s]==b[s])); s=i
print('runs:',[(hex(x),hex(y),'EQ' if z else 'DIFF') for x,y,z in runs[:20]])
# per-1KB-block difference counts
print('per-1KB diff counts:',[(i,sum(1 for j in range(i*1024,(i+1)*1024) if a[j]!=b[j])) for i in range(65)])
