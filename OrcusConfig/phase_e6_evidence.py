"""Count only fully observed SPI-counter intervals within E6 bursts."""
from collections import Counter
import json
from pathlib import Path
from phase_e6_joint import joint_observation


def analysis(path):
    rows=[json.loads(x) for x in Path(path).read_text(encoding='utf-8-sig').splitlines()]
    joint=joint_observation(rows)
    falls=Counter()
    spans=[]
    complete=0
    low=0
    for row in rows:
        o=row['observation']
        if not o['valid'] or o['ambiguous']:
            continue
        v,t=o['levels'],o['ticks_before_gpio']
        low+=v.count(0)
        changes=[i for i in range(1,24) if o['spi_low'][i]!=o['spi_low'][i-1]]
        for a,b in zip(changes,changes[1:]):
            complete+=1
            # Exclude endpoints that might straddle the increment.
            falls[sum(v[i-1]>v[i] for i in range(a+1,b))]+=1
            spans.append(t[b]-t[a])
    def n(delta,edge):
        return sum(x['n'] for x in joint['intervals'] if x['spi_increment']==delta and x['level_change']==edge)
    return dict(windows=joint['windows'],low=low,spi=sum(x['n'] for x in joint['intervals'] if x['spi_increment']),
        falls=n(1,'fall')+n(0,'fall'),rises=n(1,'rise')+n(0,'rise'),rise_with_spi=n(1,'rise'),
        paired_spans=complete,interior_falls=dict(falls),observed_tick_spans=spans,frame_clock_verified=False)


if __name__=='__main__':
    print(json.dumps({f.name:analysis(f) for f in sorted(Path('measurements').glob('e6-*-*.jsonl'))},indent=2))
