"""Common-clock decoded bus/photodiode evidence only. No HID, MMIO or control writes."""
import csv,sys,json,math
from statistics import median
from collections import defaultdict,Counter
from latch import classify
def wrap(x):return (x+62.5)%125-62.5
def center(xs):
    a=xs[0]
    return (a+median(wrap(x-a) for x in xs))%125
def inspect(rows):
    rows=list(rows)
    epochs=[];last=-1;times=[]
    for row in rows:
        k=row['event'];t=float(row['time_us'])
        if not math.isfinite(t) or t<0 or t<last:raise ValueError('clock')
        if k not in ('sof','host_in','ready','complete','gate_a','gate_b','exposure_end','motion_fall','motion_read_end','gap'):
            raise ValueError(k)
        if k=='sof':
            times.append(t);epochs.append(defaultdict(list))
        elif epochs:epochs[-1][k].append(t-times[-1])
        last=t
    if len(times)<2:raise ValueError('need bounding SOFs')
    # Never infer a missing bus token from a completion, or count the open last epoch.
    frames=epochs[:-1]
    invalid=sum(abs(b-a-125)>1 or bool(e['gap']) for a,b,e in zip(times,times[1:],frames))
    out=dict(sensorlock_verified=False,epochs=len(frames),invalid_epochs=invalid)
    if invalid:return out
    n=len(frames)
    def single(k):return all(len(e[k])==1 for e in frames)
    def series(k):return [e[k][0] for e in frames]
    out.update(in_missing_or_multiple=sum(len(e['host_in'])!=1 for e in frames),
               exposure_counts=dict(Counter(len(e['exposure_end']) for e in frames)))
    if n>=32 and single('host_in'):
        tokens=series('host_in');phase=center(tokens)
        spread=max(abs(wrap(t-phase)) for t in tokens)
        out['tin']=dict(phase_us=phase,max_deviation_us=spread)
        if spread<=2:
            out['tin']['candidate_ready_phases_us']={str(m):(phase-m)%125 for m in (22,16,12,10)}
        if single('ready'):
            # Same SOF association only. Never hide a late submission by wrapping its sign.
            margins=[x-y for x,y in zip(tokens,series('ready'))]
            out['tin'].update(nonpositive_same_epoch=sum(v<=0 for v in margins),min_same_epoch_us=min(margins))
    if single('gate_a') and single('gate_b'):
        ab=list(zip(series('gate_a'),series('gate_b')))
        out['gate']=dict(short_or_reversed=sum(b-a<5 for a,b in ab))
        if not out['gate']['short_or_reversed'] and single('exposure_end') and n>=32:
            # Require three reversible steps of B with A held fixed.
            bs=series('gate_b');es=series('exposure_end')
            cuts=[0]+[i for i in range(1,n) if abs(wrap(bs[i]-bs[i-1]))>=8]+[n]
            if len(cuts)>=5 and min(b-a for a,b in zip(cuts,cuts[1:]))>=8:
                levels=[center(bs[a:b]) for a,b in zip(cuts,cuts[1:])]
                shifts=[wrap(y-x) for x,y in zip(levels,levels[1:])]
                delay=[(x-y)%125 for x,y in zip(es,bs)]
                lag=center(delay)
                stable_a=max(series('gate_a'))-min(series('gate_a'))<=2
                stable_b=all(abs(wrap(x-z))<=2 for a,b,z in zip(cuts,cuts[1:],levels) for x in bs[a:b])
                err=max(abs(wrap(x-lag)) for x in delay)
                out['gate'].update(step_us=shifts,lag_mod125_us=lag,peak_residual_us=err,
                    follows_b=stable_a and stable_b and min(shifts)<=-8 and max(shifts)>=8 and err<=2)
    if sum(len(e['motion_read_end']) for e in frames)>=2 and sum(len(e['exposure_end']) for e in frames)>=3:
        out['motion']=classify([r for r in rows if times[0]<=float(r['time_us'])<times[-1]])
    return out
if __name__=='__main__':
    with open(sys.argv[1],encoding='utf-8-sig',newline='') as f:
        print(json.dumps(inspect(csv.DictReader(f)),indent=2))
