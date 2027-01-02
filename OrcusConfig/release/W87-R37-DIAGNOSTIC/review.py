"""Offline common-clock trace evidence. No device or register I/O."""
from collections import Counter, defaultdict
from statistics import median
from math import isfinite
import csv, json, sys
PERIOD=125.0
def circ(x): return (x+PERIOD/2)%PERIOD-PERIOD/2
def epoch_frames(rows):
    t_prev=-1.; frames=[]; starts=[]
    for r in rows:
        t=float(r["time_us"]); e=r["event"]
        if not isfinite(t) or t<0 or t<t_prev: raise ValueError("bad time")
        t_prev=t
        if e=="sof":
            starts.append(t); frames.append([])
        elif frames: frames[-1].append((t,e,r))
    if len(starts)<2: raise ValueError("missing closing SOF")
    bad=[i for i,(a,b) in enumerate(zip(starts,starts[1:])) if abs(b-a-PERIOD)>1 or any(e=="gap" for t,e,r in frames[i])]
    return starts[:-1],frames[:-1],bad

def gate(rows, calibrated_lag_bound=None):
    starts,frames,bad=epoch_frames(rows)
    result={"sensorlock_verified":False,"epochs":len(frames),"bad_epochs":bad,"absolute_follow_candidate":False}
    if bad or len(frames)<32:return result
    g=[]; x=[]
    for frame in frames:
        ts=lambda kind:[t for t,e,r in frame if e==kind]
        a,b,o=ts("gate_a"),ts("gate_b"),ts("exposure_end")
        if len(a)!=1 or len(b)!=1 or len(o)!=1:return result
        if b[0]-a[0]<5:return result
        g.append((a[0],b[0]));x.append(o[0])
    ap=[a-s for (a,b),s in zip(g,starts)]
    bp=[b-s for (a,b),s in zip(g,starts)]
    if max(ap)-min(ap)>2:return result
    cuts=[0]+[i for i in range(1,len(bp)) if abs(bp[i]-bp[i-1])>=8]+[len(bp)]
    if len(cuts)<5 or min(b-a for a,b in zip(cuts,cuts[1:]))<8:return result
    levels=[median(bp[a:b]) for a,b in zip(cuts,cuts[1:])]
    if any(abs(v-z)>2 for a,b,z in zip(cuts,cuts[1:],levels) for v in bp[a:b]):return result
    shifts=[b-a for a,b in zip(levels,levels[1:])]
    if not (min(shifts)<=-8 and max(shifts)>=8):return result
    absolute=[e-b for e,(a,b) in zip(x,g)]
    lag=median(absolute);err=max(abs(d-lag) for d in absolute)
    phase_lag=median((d%PERIOD) for d in absolute)
    result.update(absolute_lag_us=lag,phase_lag_mod125_us=phase_lag,peak_abs_residual_us=err,
                  before_gate=sum(d<=0 for d in absolute),steps_us=shifts)
    # A phase match is not a causal observation. Require independently calibrated
    # bounds and positive absolute association rather than silently wrapping.
    if calibrated_lag_bound is not None:
        lo,hi=map(float,calibrated_lag_bound)
        if not 0<lo<hi<PERIOD or not all(isfinite(v) for v in (lo,hi)):raise ValueError("invalid prior lag bound")
        result["absolute_follow_candidate"]=err<=2 and all(lo<=d<=hi for d in absolute)
    return result

def tin(rows):
    starts,frames,bad=epoch_frames(rows)
    result={"sensorlock_verified":False,"epochs":len(frames),"bad_epochs":bad,
            "calibrated":False,"report_identity_complete":False}
    if bad or len(frames)<32:return result
    # Host IN event must be decoded from bus, not inferred from completion.
    tokens=[]; ready={}; delivered=[]; faults=Counter()
    for k,frame in enumerate(frames):
        ins=[(t,r) for t,e,r in frame if e=="host_in" and r.get("endpoint")=="motion"]
        if len(ins)!=1:faults["missing_or_multiple_motion_in"]+=1;continue
        t,r=ins[0]; tid=r.get("token_id")
        if not tid or any(tid==old[2] for old in tokens):faults["missing_or_duplicate_token_id"]+=1;continue
        tokens.append((k,t,tid))
        for et,event,rr in frame:
            rid=rr.get("report_id")
            if event=="ready" and rr.get("endpoint")=="motion":
                if not rid or rid in ready:faults["ambiguous_ready"]+=1
                else:ready[rid]=(k,et)
            if event=="data_ack" and rr.get("endpoint")=="motion":
                if rr.get("token_id")!=tid or not rid or et<t:faults["invalid_ack"]+=1
                else:delivered.append((k,t,tid,rid,et))
    if len(tokens)==len(frames):
        phases=[t-starts[k] for k,t,tid in tokens]
        base=phases[0];p=(base+median(circ(x-base) for x in phases))%PERIOD
        dev=max(abs(circ(x-p)) for x in phases)
        result.update(tin_phase_us=p,max_deviation_us=dev,calibrated=dev<=2)
    result["faults"]=dict(faults)
    if faults:return result
    if len({(k,tid) for k,t,tid,rid,et in delivered})!=len(delivered) or len({rid for k,t,tid,rid,et in delivered})!=len(delivered):
        result["faults"]["duplicate_ack_or_report"]=1;return result
    margins=[]; late=0
    for k,t,tid,rid,et in delivered:
        if rid not in ready:
            result["faults"]["no_ready_match"]=result["faults"].get("no_ready_match",0)+1;continue
        rk,rt=ready[rid]
        if rt>=t:
            result["faults"]["ready_not_before_in"]=result["faults"].get("ready_not_before_in",0)+1;continue
        # First motion token after this exact ready timestamp.
        first=next((j for j,tt,ttid in tokens if tt>rt),None)
        if first is None:
            result["faults"]["unbounded_ready"]=result["faults"].get("unbounded_ready",0)+1;continue
        late+=k-first
        margins.append(t-rt)
    # Capture start/end may leave unresolved reports. Never silently count them as successful.
    missing=set(ready)-{rid for k,t,tid,rid,et in delivered}
    result.update(acknowledged=len(margins),unresolved_ready=len(missing),token_skips=late,
                  min_signed_lead_us=min(margins) if margins else None,
                  report_identity_complete=bool(margins) and not result["faults"] and not missing)
    return result

if __name__=="__main__":
    with open(sys.argv[1],encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
    print(json.dumps({"gate":gate(rows),"tin":tin(rows)},indent=2))