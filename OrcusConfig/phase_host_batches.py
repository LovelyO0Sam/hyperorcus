"""Host dispatch batches only. Never interpolate individual USB timestamps."""
import csv
import json
import sys
from pathlib import Path
from phase_trace import summary


def read(folder):
    meta = dict(s.split('=',1) for s in (folder/'meta.txt').read_text().splitlines())
    if meta['status']!='complete' or meta['schema']!='ORCUS-host-batch-v1':
        raise ValueError('incomplete trace')
    if meta.get('foreground')!='True':
        raise ValueError('foreground measurement required')
    audit=folder/'connection.json'
    if audit.exists() and json.loads(audit.read_text(encoding='utf-8-sig')).get('continuous') is not True:
        raise ValueError('USB connection interrupted')
    with (folder/'host-batches.csv').open() as f:
        rows = list(csv.DictReader(f))
    if len(rows)!=int(meta['batch_count']) or len(rows)<2:
        raise ValueError('insufficient batches')
    ticks = [int(r['start_ticks']) for r in rows]
    freq = int(meta['qpc_frequency'])
    seconds=int(meta['seconds'])
    if seconds<=0 or freq<=0 or ticks[0]<0 or ticks[-1]>=seconds*freq:
        raise ValueError('invalid trace duration')
    intervals = [(b-a)*1e6/freq for a,b in zip(ticks,ticks[1:])]
    if min(intervals)<0:
        raise ValueError('non-monotonic clock')
    n = [int(r['events']) for r in rows]
    if any(x<1 or not 0<=int(row['nonzero_motion'])<=x for x,row in zip(n,rows)):
        raise ValueError('inconsistent batch counts')
    return dict(trace=folder.name, events=sum(n),events_per_second=sum(n)/int(meta['seconds']),
                moving=sum(int(r['nonzero_motion']) for r in rows),
                multi_batches=sum(x>1 for x in n),largest_batch=max(n),
                dispatch_intervals=summary(intervals),over_250us=sum(x>250 for x in intervals))


if __name__=='__main__':
    for name in sys.argv[1:]:
        print(json.dumps(read(Path(name))))
