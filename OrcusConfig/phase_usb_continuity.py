"""Evidence for Windows physical USB removal vs host capture failures.

Only physical ORCUS and Crystal parents. Do not store system names, paths,
serial numbers or records for unrelated devices. Logs are read-only.
"""
import argparse
import json
from pathlib import Path
from datetime import datetime, timedelta, timezone
from collections import Counter


def audit_presence(rows):
    if len(rows)<2:
        raise ValueError('need two presence checks')
    ts=[datetime.fromisoformat(r['at']) for r in rows]
    gaps=[(b-a).total_seconds() for a,b in zip(ts,ts[1:])]
    if min(gaps)<0:
        raise ValueError('local time changed')
    report=dict(samples=len(rows),duration_s=round((ts[-1]-ts[0]).total_seconds(),3),
                max_poll_gap_s=round(max(gaps),3),errors=sum(bool(r.get('query_error')) for r in rows),
                bootloader_seen=any(r.get('bootloader') for r in rows))
    for role in ('mouse','receiver'):
        last=None
        changes=[]
        missing=0
        for r in rows:
            if r.get('query_error'):
                continue
            p=r.get(role)
            if not p or p.get('status')!='OK':
                missing+=1
                continue
            current=p['arrival']
            if last is not None and last!=current:
                changes.append(r['at'])
            last=current
        report[role]=dict(not_ready=missing,arrival_changes=changes)
    return report


def trace_audit(folder,events):
    meta=dict(line.split('=',1) for line in (folder/'meta.txt').read_text().splitlines())
    if meta['schema']!='ORCUS-host-batch-v1':
        raise ValueError('unknown trace schema')
    mode=meta['mode']
    pid={'wired':'0042','wireless':'0036'}[mode]
    if pid!=meta['target_pid']:
        raise ValueError('inconsistent USB identity')
    start=datetime.strptime(folder.name.split('-')[1],'%Y%m%dT%H%M%S%fZ').replace(tzinfo=timezone.utc)
    if 'start_utc' in meta:
        start=datetime.fromisoformat(meta['start_utc'].replace('Z','+00:00'))
        if start.tzinfo is None:
            raise ValueError('missing clock offset')
    stop=start+timedelta(seconds=int(meta['seconds']))
    hits=[e['utc'] for e in events if e['pid']==pid and start<=datetime.fromisoformat(e['utc'])<stop]
    count=int(meta['batch_count'])
    reasons=[]
    if meta['status']!='complete':
        reasons.append(meta['status'])
    if count<2:
        reasons.append('insufficient batches')
    if hits:
        reasons.append('physical parent removal during planned interval')
    link=folder/'connection.json'
    if link.exists() and json.loads(link.read_text(encoding='utf-8-sig')).get('continuous') is not True:
        reasons.append('USB connection check failed')
    if meta.get('foreground')!='True':
        reasons.append('not confirmed foreground')
    return dict(trace=folder.name,mode=mode,batches=count,removal_events=hits,
                eligible=not reasons,reasons=reasons)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('events',type=Path)
    p.add_argument('presence',type=Path)
    p.add_argument('traces',nargs='*',type=Path)
    a=p.parse_args()
    events=json.loads(a.events.read_text(encoding='utf-8-sig'))
    samples=[json.loads(s) for s in a.presence.read_text(encoding='utf-8-sig').splitlines()]
    print(json.dumps(dict(usb=audit_presence(samples),
          removals_by_pid=dict(Counter(e['pid'] for e in events)),
          traces=[trace_audit(f,events) for f in a.traces]),indent=2))
