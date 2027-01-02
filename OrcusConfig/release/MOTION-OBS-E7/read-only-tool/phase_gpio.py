"""Decode stock ORCUS group 1 0x9D live GPIO snapshots; no HID transport.

Input is a previously captured 47-byte payload, not an arbitrary command.
GPIO-level correlation is NOT proof of a per-frame clock or MOTION identity.
"""
import argparse
import csv
import json
import statistics
from collections import defaultdict

PORT_BITS={0:12,1:12,2:12,9:6}


def parse_payload(raw):
    if isinstance(raw,str):
        raw=bytes.fromhex(raw)
    if len(raw)!=47 or raw[0]!=1 or raw[1]!=0:
        raise ValueError('Expected a 47-byte live selector-1 snapshot (version 1, reason 0)')
    def words(offset):
        return {p:int.from_bytes(raw[offset+4*i:offset+4*i+4],'big')
                for i,p in enumerate(PORT_BITS)}
    return dict(time_tag=int.from_bytes(raw[2:6],'big'),
                retain=words(6),input=words(22),
                trailing_fields=raw[38:46].hex(),snapshot_generation=raw[46])


def analyze(rows, *, min_distinct=8):
    """Compare repeated labelled idle/moving runs, without claiming frame timing.

    Raw on-device time tags are used for dedup/order only, not microseconds;
    repeated tags are excluded, apparent backward jumps require a new run ID.
    """
    if isinstance(min_distinct,bool) or not isinstance(min_distinct,int) or min_distinct<2:
        raise ValueError('min_distinct must be an integer >=2')
    runs={}
    for row in rows:
        run=row['run_id'].strip();condition=row['condition'].strip()
        if not run or condition not in ('idle','moving'):
            raise ValueError('Expected run_id and idle/moving condition')
        v=parse_payload(row['payload_hex'])
        if run not in runs:runs[run]=dict(condition=condition,values=[],duplicates=0)
        r=runs[run]
        if r['condition']!=condition:
            raise ValueError(f'Run {run} changed condition')
        values=r['values']
        if values:
            delta=(v['time_tag']-values[-1]['time_tag'])&0xffffffff
            if not delta:r['duplicates']+=1;continue
            if delta>=0x80000000:raise ValueError(f'Run {run}: timestamp reversed; use new ID after replug')
        values.append(v)
    useful=[r for r in runs.values() if len(r['values'])>=min_distinct]
    idle=[r for r in useful if r['condition']=='idle']
    moving=[r for r in useful if r['condition']=='moving']
    def stat(r,p,b):
        x=[(e['input'][p]>>b)&1 for e in r['values']]
        return dict(high=statistics.fmean(x),
                    transitions=sum(a!=b for a,b in zip(x,x[1:]))/(len(x)-1))
    pins={}
    candidates=[]
    for p,n in PORT_BITS.items():
        for b in range(n):
            key=f'P{p}.{b:02d}'
            iv=[stat(r,p,b) for r in idle];mv=[stat(r,p,b) for r in moving]
            pins[key]=dict(idle=iv,moving=mv)
            if len(iv)<2 or len(mv)<2:continue
            # A *candidate* active-low motion-correlated signal only. This
            # cannot discriminate movement-triggered lighting or input pins.
            idle_high=min(x['high'] for x in iv)
            moving_high=max(x['high'] for x in mv)
            if idle_high>=.95 and idle_high-moving_high>=.2:
                candidates.append(dict(pin=key,idle_high_min=idle_high,
                                       moving_high_max=moving_high,
                                       interpretation='movement-correlated active-low candidate only'))
    return dict(runs={name:dict(condition=r['condition'],distinct=len(r['values']),
                              duplicate_tags=r['duplicates']) for name,r in runs.items()},
                eligible_idle_runs=len(idle),eligible_moving_runs=len(moving),
                candidates=candidates,pins=pins,
                frame_clock_verified=False,clock_units_assumed=False)


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('csv')
    args=ap.parse_args()
    with open(args.csv,encoding='utf-8-sig',newline='') as f:
        print(json.dumps(analyze(csv.DictReader(f)),indent=2))

if __name__=='__main__':main()
