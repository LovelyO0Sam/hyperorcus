"""W232 descriptive ACCA contrasts. All four bins come from one DMA run."""
import argparse
import csv
from pathlib import Path
from boundary231 import profile_key

BINS = ('00','01','10','11')
N = (2044,2048,2048,2048)


def metrics(row):
    z = [int(row['z'+k]) for k in BINS]
    sums = [int(row['s'+k]) for k in BINS]
    for count,zeros,total in zip(N,z,sums):
        if not (0 <= zeros <= count and count-zeros <= total <= 31*(count-zeros)):
            raise ValueError('inconsistent counters')
    if any(4*z[i] > N[i] for i in (0,3)):
        raise ValueError('insufficient motion in unchanged bins')
    p = [a/n for a,n in zip(z,N)]
    avg = [a/n for a,n in zip(sums,N)]
    base = (avg[0]+avg[3])/2
    # Elevated zeros on delay, loss on delay, gain on return, mean stable motion.
    return p[1] - max(p[0],p[2],p[3]), 1-avg[1]/base, avg[2]/base-1, base


def compare(rows):
    for i in range(len(rows)-3):
        batch = rows[i:i+4]
        try:
            keys = [profile_key(r) for r in batch]
            if not all(keys) or ''.join(k[0] for k in keys)!='ACCA' or len({k[1] for k in keys})!=1:
                continue
            scores = [metrics(r) for r in batch]
        except (ValueError,KeyError,TypeError):
            continue
        gap = [min(a,b)-max(c,d) for a,c,d,b in zip(*scores)][:3]
        yield i+2, keys[0][1], scores, gap


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file',type=Path)
    with parser.parse_args().file.open(encoding='utf-8-sig',newline='') as f:
        blocks=list(compare(list(csv.DictReader(f))))
    print('matched ACCA:',len(blocks),'| excess zeros, loss, rebound, stable mean')
    for line,key,values,gap in blocks:
        print('line',line,key)
        for group,score in zip('ACCA',values):
            print(group,*(round(x,4) for x in score))
        print('min(A)-max(C)',*(round(x,4) for x in gap))
