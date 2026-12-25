"""Test the 'per-page reused keystream' hypothesis on EGG FWFILE payloads (offline only)."""
import collections, hashlib, math, itertools, zlib
from pathlib import Path
D=Path(r'D:\code\xa25\egg_fw')
FS=['EL1_133.bin','EL1_135.bin','EL1_137.bin','EL1_140.bin','EL1_142.bin','EL1_143.bin',
    'OP1_140.bin','OP1_142.bin','OP1_143.bin']
def ent(d):
    c=collections.Counter(d); n=len(d)
    return -sum((v/n)*math.log2(v/n) for v in c.values())
def pages(d): return [d[i:i+1024] for i in range(0,len(d),1024)]

for fn in ['EL1_140.bin','OP1_140.bin','EL1_133.bin']:
    d=(D/fn).read_bytes(); P=pages(d)
    print('\n'+'='*90); print(fn)
    # identify repeated page B
    c=collections.Counter(P); B,n=c.most_common(1)[0]
    idx=[i for i,p in enumerate(P) if p==B]
    print('repeated page B index range', idx[0],idx[-1],'count',len(idx))
    print('B: 16B aligned blocks distinct=%d of 64, chi2=%.1f' %
          (len(set(B[i:i+16] for i in range(0,1024,16))),
           sum((collections.Counter(B).get(i,0)-4)**2/4 for i in range(256))))
    uniq=[(i,p) for i,p in enumerate(P) if p!=B]
    print('unique pages',len(uniq),[i for i,_ in uniq])
    # XOR of unique page pairs
    eqs=[]; ents=[]; zs=[]
    for (i,a),(j,b) in itertools.combinations(uniq,2):
        x=bytes(u^v for u,v in zip(a,b))
        eqs.append(sum(1 for u,v in zip(a,b) if u==v)/1024)
        ents.append(ent(x)); zs.append(x.count(0))
    print('page-pair XOR: eqfrac mean=%.5f min=%.5f max=%.5f | entropy mean=%.4f | zero-count mean=%.1f (chance=4.0)' %
          (sum(eqs)/len(eqs),min(eqs),max(eqs),sum(ents)/len(ents),sum(zs)/len(zs)))
    # column-wise (mod 1024) statistics over the unique pages => if common keystream, columns share plaintext distribution
    cols=[collections.Counter(p[k] for _,p in uniq) for k in range(1024)]
    mc=[x.most_common(1)[0][1] for x in cols]
    print('column mode count over %d unique pages: max=%d mean=%.2f (chance ~2)'%(len(uniq),max(mc),sum(mc)/1024))
    print('B entropy %.4f, B zlib %d'%(ent(B),len(zlib.compress(B,9))))
    # does B relate to any unique page by XOR? count equal bytes
    print('B vs unique pages equal-byte fractions:', [round(sum(1 for u,v in zip(B,p) if u==v)/1024,4) for _,p in uniq[:8]])

# Cross-file: is B shared? and are B's related?
print('\n'+'#'*90)
Bs={}
for fn in FS:
    P=pages((D/fn).read_bytes()); B,n=collections.Counter(P).most_common(1)[0]
    Bs[fn]=B
    print('%-16s B sha %s reps %d'%(fn,hashlib.sha256(B).hexdigest()[:20],n))
for a,b in itertools.combinations(FS,2):
    if Bs[a]==Bs[b]: continue
    x=bytes(u^v for u,v in zip(Bs[a],Bs[b]))
    print('B xor %-14s ^ %-14s : eqfrac=%.4f ent=%.4f'%(a,b,sum(1 for u,v in zip(Bs[a],Bs[b]) if u==v)/1024,ent(x)))
