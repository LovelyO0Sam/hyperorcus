"""Probe repeating-keystream / scramble structure in EGG FWFILE blocks. Read-only."""
import collections, hashlib, math, re
from pathlib import Path

D = Path(r'D:\code\xa25\egg_fw')
FS = ['EL1_133.bin','EL1_135.bin','EL1_137.bin','EL1_140.bin','EL1_142.bin','EL1_143.bin',
      'OP1_140.bin','OP1_142.bin','OP1_143.bin']

def ent(d):
    c=collections.Counter(d); n=len(d)
    return -sum((v/n)*math.log2(v/n) for v in c.values())

for fn in FS:
    d = (D/fn).read_bytes()
    print('\n' + '='*90)
    print(fn, 'len', len(d))
    # aligned 1024B blocks
    c = collections.Counter(d[i:i+1024] for i in range(0,len(d),1024))
    print('  1024B aligned: distinct=%d  counts=%s' % (len(c), sorted(c.values(), reverse=True)[:12]))
    top, cnt = c.most_common(1)[0]
    idx = [i//1024 for i in range(0,len(d),1024) if d[i:i+1024]==top]
    print('  top-1024B occurrences at block idx:', idx)
    # per position mod 1024: modal byte and count
    cols = [collections.Counter(d[p+1024*k] for k in range(65)) for p in range(1024)]
    mc = [x.most_common(1)[0] for x in cols]
    strong = [v for _,v in mc]
    print('  mod-1024 column mode counts: min=%d max=%d mean=%.2f  >=8: %d  >=16: %d  >=32: %d' %
          (min(strong), max(strong), sum(strong)/1024,
           sum(1 for v in strong if v>=8), sum(1 for v in strong if v>=16), sum(1 for v in strong if v>=32)))
    # keystream guess = modal byte; decrypt with candidate constant guess 0xFF / 0x00
    for const in (0xFF, 0x00):
        key = bytes(m[0]^const for m in mc)
        p = bytes(d[i]^key[i%1024] for i in range(len(d)))
        zf = p.count(0xFF)/len(p); z0 = p.count(0x00)/len(p)
        print('  assume plaintext-const=0x%02x -> key sha=%s  decrypted: 0xFF=%.3f 0x00=%.3f ent=%.4f zlib=%d' %
              (const, hashlib.sha256(key).hexdigest()[:16], zf, z0, ent(p), len(__import__('zlib').compress(p[:65536],9))))
        print('    decrypted head64:', p[:64].hex(' '))
    # 16-byte aligned equality patterns across two files
    eqpat = tuple(hashlib.sha256(d[i:i+16]).digest()[:4] for i in range(0,len(d),16))
    globals().setdefault('pats',{})[fn] = eqpat

# check if equality *pattern* (which 16B blocks equal which) is shared
print('\n' + '#'*90)
print('Comparing 16B-block equality patterns:')
ks=list(pats)
def pat_of(h):
    m={}; out=[]
    for x in h:
        if x not in m: m[x]=len(m)
        out.append(m[x])
    return out
p0 = pat_of(pats[ks[0]])
print('  first pattern classes:', len(set(p0)), 'of', len(p0))
for k in ks[1:]:
    pk = pat_of(pats[k])
    same = sum(1 for a,b in zip(p0,pk) if a==b)
    # equivalently: identical equality relation
    rel = all((p0[i]==p0[j]) == (pk[i]==pk[j]) for i,j in __import__('itertools').combinations(range(len(p0)),2))
    print('  %-16s vs %-16s identical-relation=%s (same class ids at %d/%d)' % (ks[0], k, rel, same, len(p0)))
