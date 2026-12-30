"""Audit a common-clock optical/SPI/USB trace. No device access."""
import argparse, csv, json, math
from collections import Counter
from statistics import median

def summary(values):
    if not values:
        return None
    values=sorted(values)
    return dict(n=len(values),minimum=values[0],median=median(values),
                p99=values[math.ceil(.99*len(values))-1],maximum=values[-1])

def audit(rows,hz=8000,tolerance_us=5,min_processing_us=0):
    if hz<=0 or not math.isfinite(tolerance_us) or not 0<=tolerance_us<500000/hz:
        raise ValueError('invalid polling rate or tolerance')
    if not math.isfinite(min_processing_us) or min_processing_us<0:
        raise ValueError('invalid processing budget')
    period=1e6/hz
    counts=Counter()
    errors=Counter()
    examples=[]
    spans={k:[] for k in ('usb_interval','pulse_to_optical','optical_to_read',
                         'read_duration','end_to_usb','optical_to_usb','optical_interval')}
    seen=set()
    window=[]
    previous=None
    previous_usb=None
    previous_optical=None
    matched=unknown=clean=0
    def fault(key):
        errors[key]+=1
        if len(examples)<12:
            examples.append(dict(usb_us=t,reason=key))
    for line,row in enumerate(rows,2):
        t=float(row['time_us'])
        kind=row['event'].strip()
        tag=(row.get('frame_id') or '').strip()
        if kind not in ('pulse','optical','read','end','usb') or not math.isfinite(t) or (previous is not None and t<previous):
            raise ValueError(f'bad event or unsorted time on line {line}')
        previous=t
        counts[kind]+=1
        if kind=='optical':
            if previous_optical is not None:
                spans['optical_interval'].append(t-previous_optical)
            previous_optical=t
        if kind!='usb':
            window.append((kind,t,tag))
            continue
        tags={v for k,_,v in window if k in ('optical','read') and v}
        if tag: tags.add(tag)
        reused=bool(tags & seen)
        seen.update(tags)
        if previous_usb is None:
            previous_usb=t
            window=[]
            continue
        start,previous_usb=previous_usb,t
        spans['usb_interval'].append(t-start)
        valid=abs(t-start-period)<=tolerance_us
        if not valid:
            fault('usb_cadence')
        events,window=window,[]
        histogram=Counter(k for k,_,_ in events)
        for k in ('pulse','optical','read','end'):
            if histogram[k]!=1:
                fault(('missing_' if not histogram[k] else 'multiple_')+k)
                valid=False
        if not valid:
            continue
        (_,a,_),(_,b,o),(_,c,r),(_,d,_)=events
        if [e[0] for e in events]!=['pulse','optical','read','end'] or not start<a<b<c<d<t:
            fault('order_or_insufficient_resolution')
            continue
        for key,x in zip(('pulse_to_optical','optical_to_read','read_duration','end_to_usb','optical_to_usb'),(b-a,c-b,d-c,t-d,t-b)):
            spans[key].append(x)
        if c-b<min_processing_us:
            fault('processing_budget')
            continue
        clean+=1
        if not (o and r and tag):
            unknown+=1
        elif o!=r or r!=tag:
            fault('identity_mismatch')
        elif reused:
            fault('reused_frame')
        else:
            matched+=1
    if counts['usb']<2:
        raise ValueError('need at least two completed USB reports')
    return dict(target_hz=hz,min_processing_us=min_processing_us,tolerance_us=tolerance_us,events=dict(counts),windows=counts['usb']-1,
                timing_candidates=clean,identity_unknown=unknown,matched_independent_ids=matched,
                errors=dict(errors),examples=examples,us={k:summary(v) for k,v in spans.items()})

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv')
    p.add_argument('--hz',type=int,default=8000)
    p.add_argument('--tolerance-us',type=float,default=5)
    p.add_argument('--min-processing-us',type=float,default=0)
    a=p.parse_args()
    with open(a.csv,encoding='utf-8-sig',newline='') as f:
        print(json.dumps(audit(csv.DictReader(f),a.hz,a.tolerance_us,a.min_processing_us),indent=2))
