"""W233 fixed-width scan. Compare contiguous A-C-C-A at one read point."""
import argparse
import csv
from pathlib import Path
from datetime import datetime
from transition232 import compare as transitions


def compare(rows):
    for line, key, scores, gaps in transitions(rows):
        block = rows[line-2:line+2]
        try:
            points = {r['read_us'] for r in block}
            if len(points) != 1 or not points <= {'68','70','72','74'}:
                continue
            times = [datetime.fromisoformat(r['timestamp']) for r in block]
            if any(b <= a for a,b in zip(times,times[1:])):
                continue
            if (times[-1]-times[0]).total_seconds() > 600:
                continue
        except (ValueError,TypeError,KeyError):
            continue
        # Each row contains bins 00,01,10,11. With simple accumulation
        # the missing counts on 01 should return on 10 (loss - gain ~ 0).
        residuals = [v[1]-v[2] for v in scores]
        yield line, key, int(block[0]['read_us']), gaps, [v[3] for v in scores], residuals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file',type=Path)
    with parser.parse_args().file.open(encoding='utf-8-sig',newline='') as f:
        rows = list(csv.DictReader(f))
    blocks = sorted(compare(rows),key=lambda b:(b[1],b[2],b[0]))
    print('matched ACCA:',len(blocks),'of',len(rows),'rows')
    print('gaps = min(A) - max(C) for excess zeros, loss, rebound')
    last = None
    for line,key,t,gaps,means,residuals in blocks:
        if last != key:
            print(key)
            last = key
        print(f'line {line}, read {t} us, model edge ({t-4},{t}] us')
        for name,values in [('gaps',gaps),('stable means ACCA',means),('loss minus rebound ACCA',residuals)]:
            print(' ',name,*(round(x,4) for x in values))


if __name__=='__main__':
    main()
