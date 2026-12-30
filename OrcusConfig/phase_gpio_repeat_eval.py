"""Pre-registered P0.08 independent repeat analysis; never opens a device.

Numeric gates are kept separate. A passing statistical gate does not identify
an electrical signal or prove human actions / frame timing. See
PHASE_REPEAT_PROTOCOL.md for the pre-acquisition definitions.
"""
from pathlib import Path
import argparse
import csv
import json
import re
from phase_gpio import parse_payload

PLAN=('idle','moving','lifted','idle','moving','lifted')
MASK=1<<8
MIN_DISTINCT=80
MIN_HOST_GAP_MS=199.0 # tolerance only for rounded host timestamps
MAX_HOST_MS=20010
ROOT=Path(__file__).resolve().parent

def summarize(rows,condition,run_id):
    times=[]
    tags=[]
    low=0
    duplicates=0
    for row in rows:
        if row['condition']!=condition or row['run_id']!=run_id:
            raise ValueError('trial label mismatch')
        tm=float(row['host_ms'])
        if not 0<=tm<=MAX_HOST_MS or times and tm-times[-1]<MIN_HOST_GAP_MS:
            raise ValueError('host sample cadence invalid')
        times.append(tm)
        x=parse_payload(row['payload_hex'])
        tag=x['time_tag']
        if tags:
            delta=(tag-tags[-1])&0xffffffff
            if delta==0:
                duplicates+=1
                continue
            if delta>=0x80000000:raise ValueError('device tag reversed or reset')
        tags.append(tag)
        low+=not bool(x['input'][0]&MASK)
    if not tags:raise ValueError('no valid time tags')
    n=len(tags)
    return dict(run_id=run_id,condition=condition,raw_rows=len(times),distinct=n,
                low=int(low),high=n-int(low),low_fraction=float(low/n),
                duplicate_tags=duplicates,min_host_gap_ms=round(min(b-a for a,b in zip(times,times[1:])),3) if len(times)>1 else None,
                eligible=(n>=MIN_DISTINCT))

def gates(trials):
    if [r['condition'] for r in trials]!=list(PLAN):
        raise ValueError('expected the six pre-registered trial labels')
    groups={k:[r['low_fraction'] for r in trials if r['condition']==k]
            for k in ('idle','moving','lifted')}
    valid=all(r['eligible'] for r in trials)
    idle=max(groups['idle']);moving=min(groups['moving']);lifted=max(groups['lifted'])
    delta_idle=moving-idle
    delta_lift=moving-lifted
    return dict(pin='P0.08',trial_count=len(trials),qualified=valid,
                min_moving_minus_max_idle_pp=round(delta_idle*100,3),
                min_moving_minus_max_lifted_pp=round(delta_lift*100,3),
                idle_pass=valid and idle<=.05,
                original_threshold_numeric_pass=valid and idle<=.05 and delta_idle>=.20-1e-12,
                lifted_contrast_numeric_pass=valid and lifted<=.05 and delta_lift>=.10-1e-12,
                human_actions_independently_verified=False,
                lifted_contrast_requires_user_confirmation=True,
                frame_clock_verified=False,signal_role_verified=False,
                trials=trials)

def analyze_status(path):
    p=Path(path).resolve()
    backups=(ROOT/'backups').resolve()
    if p.parent!=backups or not p.name.startswith('gpio-series-repeat-') or p.suffix!='.json':
        raise ValueError('expected the local repeat-status JSON')
    status=json.loads(p.read_text(encoding='utf-8'))
    if status['state']!='completed' or status['plan']!=list(PLAN):
        raise ValueError('only completed pre-registered repeat series can be evaluated')
    results=status['completed']
    if len(results)!=6:raise ValueError('incomplete series')
    out=[]
    for i,r in enumerate(results):
        condition=PLAN[i]
        run_id=f'{condition}-{status["run_id"]}-{i+1}'
        expected='gpio-live-'+run_id+'.csv'
        if r['trial']!=run_id or r['file']!=expected:
            raise ValueError('unexpected trial identity')
        if r['device'].get('mode')!='wired USB' or not r['device'].get('firmware_family','').startswith('ZERO beta7-compatible'):
            raise ValueError('unexpected device mode/version')
        with (backups/expected).open(encoding='utf-8',newline='') as f:
            rows=list(csv.DictReader(f))
        result=summarize(rows,condition,run_id)
        if result['raw_rows']!=r['rows'] or result['distinct']!=r['distinct_tags']:
            raise ValueError('raw CSV does not match completed status')
        out.append(result)
    return gates(out)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('status')
    args=a.parse_args()
    print(json.dumps(analyze_status(args.status),indent=2))
