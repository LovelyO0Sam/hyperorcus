"""Bounded E5 or E6 acquisition. Every burst has an independent time origin."""
from collections import Counter
from pathlib import Path
import json
import time
import argparse
import subprocess
import sys


def summarize(rows):
    gaps, changes, falling, rising = (Counter() for _ in range(4))
    lows = valid = 0
    for row in rows:
        obs = row['observation']
        if not obs['valid']:
            continue
        t, v = obs['ticks_before_gpio'], obs['levels']
        if len(t)!=32 or len(v)!=32 or any(x not in (0,1) for x in v):
            raise ValueError('bad E5 record')
        valid += 1
        lows += v.count(0)
        changes[sum(x!=y for x,y in zip(v,v[1:]))] += 1
        for i, tick in enumerate(t):
            gap = tick - (t[i-1] if i else 0)
            if not 3 <= gap <= 127:
                raise ValueError('invalid tick interval')
            gaps[gap] += 1
            if i and v[i]!=v[i-1]:
                (rising if v[i] else falling)[gap] += 1
    return dict(total=len(rows),valid=valid,low=lows,samples=32*valid,
                changes_per_burst=dict(changes),gaps=dict(gaps),
                falling_by_gap=dict(falling),rising_by_gap=dict(rising),
                frame_clock_verified=False)


def collect(condition,version):
    if version=='e6':
        from obs_e6_reader import get_once
        from phase_e6_joint import joint_observation as analyze
    else:
        from obs_e5_reader import get_once
        analyze=summarize
    path = Path(__file__).parent/'measurements'/time.strftime(version+'-'+condition+'-%Y%m%d-%H%M%S.jsonl')
    rows = []
    with path.open('x',encoding='utf8') as f:
        print(path.name,flush=True)
        for i in range(40):
            start = time.monotonic()
            row = get_once()
            row['condition'] = condition
            rows.append(row)
            print(json.dumps(row),file=f,flush=True)
            if not row['observation']['valid']:
                break
            if i<39:
                time.sleep(max(0,.21+(i%7)*.002-(time.monotonic()-start)))
    print(json.dumps(analyze(rows)))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('condition',choices=['uncontrolled','moving','idle','lifted'])
    parser.add_argument('--worker',action='store_true')
    parser.add_argument('--version',choices=['e5','e6'],default='e5')
    args = parser.parse_args()
    if args.worker:
        collect(args.condition,args.version)
    else:
        subprocess.run([sys.executable,'-B',__file__,args.condition,'--worker','--version',args.version],timeout=18,check=True)
