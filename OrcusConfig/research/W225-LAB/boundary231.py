"""Offline W231 four-run comparison. Use the CSV written by PulseStudy."""
import argparse
import csv
from pathlib import Path
import re


def condition(row):
    if row['remaining']!='0':
        return None
    return profile_key(row)


def profile_key(row):
    if row['valid']!='1' or row['state']!='4':
        return None
    m=re.fullmatch(r'([AC]) · (基础配方|10000 档) · flags=(\d+)( filter=\d+ profile=\d+ stage=\d+ CPI=\d+/\d+ MS=[01])',row['profile_text'])
    if not m:
        return None
    group,mode,flags,tail=m.groups()
    flags=int(flags)
    if bool(flags&1)!=(group=='C') or bool(flags&2)!=(mode=='10000 档'):
        return None
    return group,(mode,flags&~1,tail)


def compare(rows):
    for index in range(len(rows)-3):
        batch=rows[index:index+4]
        keys=[condition(r) for r in batch]
        if not all(keys) or ''.join(k[0] for k in keys)!='ACCA' or len({k[1] for k in keys})!=1:
            continue
        hist=[[int(r['hold'+str(c)]) for c in (68,70,72)] for r in batch]
        if any(min(h)<0 or not sum(h)<=int(r['candidates'])<=63 for h,r in zip(hist,batch)):
            continue
        # Require both A runs to support the same bin. Compare with the
        # larger C count in that bin. This is descriptive, not a p-value.
        gap=[min(a,b)-max(c,d) for a,c,d,b in zip(*hist)]
        yield index+2,keys[0][1],hist,gap


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file',nargs='?',type=Path,default=Path.home()/'Documents/ORCUS-Pulse/boundary-w231.csv')
    with parser.parse_args().file.open(encoding='utf-8-sig',newline='') as f:
        blocks=list(compare(list(csv.DictReader(f))))
    print('matched ACCA:',len(blocks),'| bins: 66-70, 68-72, 70-74 us')
    for line,key,hist,gap in blocks:
        print('line',line,key,'A C C A',hist,'min(A)-max(C)',gap)
