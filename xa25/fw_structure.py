"""Read-only structural / container / crypto-indicator analysis of FWFILE & XA25 blobs."""
import sys, hashlib, math, collections, struct, zlib, bz2, lzma, itertools
from pathlib import Path

FILES = sorted(Path(r'D:\code\xa25\egg_fw').glob('*_1??.bin')) + [Path(r'D:\code\xa25\xa25v0202.fw')]

MAGICS = {
    b'\x1f\x8b': 'gzip', b'x\x9c': 'zlib(cm=8)', b'x\xda': 'zlib', b'x\x01': 'zlib',
    b'BZh': 'bzip2', b'\x5d\x00\x00': 'lzma-alone', b'\xfd7zXZ': 'xz',
    b'\x04\x22\x4d\x18': 'lz4-frame', b'\x28\xb5\x2f\xfd': 'zstd',
    b'PK\x03\x04': 'zip', b'Rar!': 'rar', b'7z\xbc\xaf\x27\x1c': '7z',
    b'\x89PNG': 'png', b'MZ': 'PE', b'\x7fELF': 'ELF',
    b'\x00\x00\x01\x00': 'ICO/BMP-info', b'\x99\x99\x99\x99': '?',
    b'SLZ1': 'SLZ1', b'FWFILE': 'FWFILE',
}

def ent(d):
    if not d: return 0.0
    c = collections.Counter(d)
    n = len(d)
    return -sum((v/n)*math.log2(v/n) for v in c.values())

def chisq(d):
    c = collections.Counter(d); n = len(d); e = n/256
    return sum((c.get(i,0)-e)**2/e for i in range(256))

def show(name, d):
    print('\n' + '='*96)
    print('%s  size=%d (0x%x)  sha256=%s' % (name, len(d), len(d), hashlib.sha256(d).hexdigest()))
    print('global entropy %.5f  unique=%d  chi2=%.1f (uniform 256 expect ~255)' % (ent(d), len(set(d)), chisq(d)))
    # magic at head
    for m,v in MAGICS.items():
        if d.startswith(m): print('  HEAD MAGIC', v, m)
    off = d.find(b'\x5d\x00\x00\x80\x00')
    if 0 <= off < 1024: print('  lzma-alone props near', off)
    # printable strings
    import re
    ss = [(m.start(), m.group()) for m in re.finditer(rb'[ -~]{6,}', d)]
    print('  printable runs >=6:', len(ss), 'longest:', max((len(s) for _,s in ss), default=0))
    for o,s in ss[:8]: print('     @0x%x %s' % (o, s[:80]))
    # head/tail hex
    print('  head64:', d[:64].hex(' '))
    print('  tail64:', d[-64:].hex(' '))
    # window entropy (1024)
    W = 1024
    ws = [ent(d[i:i+W]) for i in range(0, len(d), W)]
    print('  1024B-window entropy: min=%.4f max=%.4f mean=%.4f  first8=%s last8=%s' %
          (min(ws), max(ws), sum(ws)/len(ws), [round(x,3) for x in ws[:8]], [round(x,3) for x in ws[-8:]]))
    # lowest-entropy windows
    order = sorted(range(len(ws)), key=lambda i: ws[i])[:5]
    print('  lowest windows:', [(hex(i*W), round(ws[i],4)) for i in order])
    # aligned duplicate blocks (ECB indicator)
    for bs in (8, 16, 32):
        c = collections.Counter(d[i:i+bs] for i in range(0, len(d)-bs+1, bs))
        dup = sum(v-1 for v in c.values() if v > 1)
        print('  aligned %2dB blocks: distinct=%d dup_extra=%d top=%s' %
              (bs, len(c), dup, [(k.hex(), v) for k,v in c.most_common(2)]))
    # any duplicate 16B window anywhere (sliding, step1) via hash of 16B
    seen = {}
    dup16 = 0
    for i in range(0, min(len(d)-16, 200000)):
        k = d[i:i+16]
        if k in seen: dup16 += 1
        seen[k] = i
    print('  sliding-16B duplicate count (whole file):', dup16)
    # runs / repeated bytes
    maxrun = 0; runval = None; runstart=0
    i=0
    while i < len(d):
        j=i
        while j<len(d) and d[j]==d[i]: j+=1
        if j-i>maxrun: maxrun=j-i; runval=d[i]; runstart=i
        i=j
    print('  longest identical-byte run: %d (0x%02x @0x%x)' % (maxrun, runval, runstart))
    # autocorrelation on bit level: fraction equal bytes at lag
    for lag in (1,2,4,8,16,32,64,128,256,512,1024,2048,4096,8192,16384,32768):
        if lag >= len(d): continue
        eq = sum(1 for i in range(0, len(d)-lag, 7) if d[i]==d[i+lag])
        n = len(range(0, len(d)-lag, 7))
        print('    eqfrac lag=%6d : %.4f' % (lag, eq/n), end='')
    print()
    # compression trials on first 64K and whole
    for nm, fn in (('zlib', zlib.compress), ('bz2', bz2.compress), ('lzma', lzma.compress)):
        try:
            r = fn(d[:65536], 9) if nm=='zlib' else fn(d[:65536])
            print('  %s(first 64K) -> %d (ratio %.4f)' % (nm, len(r), len(r)/min(65536,len(d))))
        except Exception as e: print('  ', nm, 'ERR', e)
    # zlib/gzip/deflate decompress attempts from every offset, report successes
    ok = []
    for i in range(0, min(len(d), 4096), 1):
        try:
            o = zlib.decompressobj()
            r = o.decompress(d[i:i+4096])
            if len(r) > 64: ok.append((hex(i), len(r), r[:16].hex()))
        except Exception: pass
    print('  raw-deflate successes from first 4K offsets:', ok[:5], 'count', len(ok))

def compare(a, b, na, nb):
    n = min(len(a), len(b))
    x = bytes(p ^ q for p,q in zip(a[:n], b[:n]))
    print('\n' + '-'*96)
    print('XOR %s ^ %s (n=%d)' % (na, nb, n))
    print('  entropy %.5f chi2 %.1f equal-byte fraction %.5f' %
          (ent(x), chisq(x), sum(1 for p,q in zip(a[:n],b[:n]) if p==q)/n))
    z = sum(1 for c in x if c == 0)
    print('  zero bytes %d (%.4f)  longest zero run %d' % (z, z/n, max((len(l) for l in __import__('re').findall(rb'\x00+', x)), default=0)))
    print('  xor head32:', x[:32].hex(' '))
    # 16B-block equality of xor (ECB/shared-keystream indicator)
    c = collections.Counter(x[i:i+16] for i in range(0,n-15,16))
    print('  aligned16 distinct=%d dup_extra=%d' % (len(c), sum(v-1 for v in c.values() if v>1)))
    return x

if __name__ == '__main__':
    data = {f.name: f.read_bytes() for f in FILES}
    for k,d in data.items(): show(k,d)
    print('\n\n' + '#'*96 + '\nPAIRWISE COMPARISONS')
    keys = list(data)
    # EL1 vs OP1 same ID, and EL1_140 vs EL1_133 etc
    for rid in ('133','135','137','140','142','143'):
        compare(data['EL1_%s.bin'%rid], data['OP1_%s.bin'%rid], 'EL1_'+rid, 'OP1_'+rid)
    for tag in ('EL1','OP1'):
        for a,b in itertools.combinations(('133','135','137','140','142','143'),2):
            x = compare(data['%s_%s.bin'%(tag,a)], data['%s_%s.bin'%(tag,b)], tag+'_'+a, tag+'_'+b)
