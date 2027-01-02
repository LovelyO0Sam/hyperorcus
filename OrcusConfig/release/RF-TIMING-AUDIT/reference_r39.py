"""Auto T_IN evidence-only port timing selection; no HID, MMIO or actuation.
Trace must independently decode USB IN / DATA ACK and correlate report IDs with
the intended host token from a common-clock generation/ready trace.
"""
import csv,json,math,sys
from collections import Counter
from statistics import median
PERIOD=125.0
MARGINS=(22,16,12,10)
def circular(x):return (x+PERIOD/2)%PERIOD-PERIOD/2
def inspect(rows,margin,port,model_only=True):
    if margin not in MARGINS or not port:raise ValueError("margin/port")
    sof=[];tokens={};ready={};acks={};fault=Counter();last=-1.;epoch=-1
    for r in rows:
        t=float(r["time_us"]);e=r["event"]
        if not math.isfinite(t) or t<0 or t<last:raise ValueError("clock disorder")
        last=t
        if e=="gap":fault["capture_gap"]+=1
        if e=="sof":
            if sof and abs(t-sof[-1]-PERIOD)>1:fault["irregular_sof"]+=1
            sof.append(t);epoch+=1
        if r.get("endpoint")!="motion":continue
        if e=="host_in":
            tid=r.get("token_id")
            if not tid or tid in tokens or epoch<0:fault["duplicate_or_missing_token"]+=1
            else:tokens[tid]=(t,epoch)
        elif e=="ready":
            rid=r.get("report_id");target=r.get("expected_token_id")
            if not rid or rid in ready or not target:fault["missing_or_duplicate_expected_identity"]+=1
            else:ready[rid]=(t,target)
        elif e=="data_ack":
            rid=r.get("report_id");tid=r.get("token_id")
            if not rid or rid in acks or not tid:fault["duplicate_or_missing_ack"]+=1
            else:acks[rid]=(t,tid)
    if len(sof)<2:fault["no_closed_epoch"]+=1
    count=Counter(k for t,k in tokens.values())
    if len(sof)>=2 and any(count[i]!=1 for i in range(len(sof)-1)):fault["missing_or_multiple_motion_in"]+=1
    bounded={i:(t,k) for i,(t,k) in tokens.items() if k<len(sof)-1}
    phases=[t-sof[k] for t,k in bounded.values()]
    p=(phases[0]+median(circular(x-phases[0]) for x in phases))%PERIOD if phases else None
    spread=max((abs(circular(x-p)) for x in phases),default=math.inf) if p is not None else math.inf
    lead=[];slips=Counter();used=set()
    for rid,(rt,target) in ready.items():
        if target not in bounded:fault["target_outside_closed_trace"]+=1;continue
        tt,ep=bounded[target]
        if target in used:fault["target_collision"]+=1
        used.add(target);lead.append(tt-rt)
        if rt>=tt:slips["ready_at_or_after_deadline"]+=1
        ack=acks.get(rid)
        if ack is None:slips["no_ack"]+=1;continue
        at,act=ack
        if act not in bounded:fault["ack_token_unknown"]+=1;continue
        actual,ae=bounded[act]
        if at<actual or at>=actual+PERIOD or at<rt:fault["ack_order_impossible"]+=1
        if act!=target:slips["wrong_token"]+=1
    for rid in acks:
        if rid not in ready:fault["ack_without_ready"]+=1
    n=len(lead)
    # Every bounded motion token must have one intended report in a controlled trial.
    if used!=set(bounded):fault["uncovered_token"]+=len(set(bounded)-used)
    upper=1-math.exp(math.log(.05)/n) if n and not slips and not fault else None
    # At 8K, 3 s = 24,000 tokens. Require full trial coverage, stable token
    # phase, calibrated lead, and zero observed slips. No extrapolation.
    safe=(n>=24000 and not fault and not slips and spread<=2 and lead
          and abs(median(lead)-margin)<=2 and min(lead)>=margin-3 and min(lead)>0)
    return dict(sensorlock_verified=False,model_only=model_only,port=port,margin=margin,n=n,
        tin_phase_us=p,max_phase_deviation_us=spread if math.isfinite(spread) else None,
        observed_median_lead=median(lead) if lead else None,min_lead=min(lead) if lead else None,
        slips=dict(slips),faults=dict(fault),zero_slip_95_upper_iid=upper,passed=bool(safe))
def choose(results):
    if not results:return None
    ports={r["port"] for r in results}; models={r["model_only"] for r in results}
    if len(ports)!=1 or len(models)!=1:raise ValueError("incomparable ports/evidence")
    by={r["margin"]:r for r in results}
    if len(by)!=len(results):raise ValueError("duplicate margin trial")
    return next((m for m in reversed(MARGINS) if m in by and by[m]["passed"]),None)
if __name__=="__main__":
    if len(sys.argv)!=4:raise SystemExit("autotin.py trace.csv margin port-label")
    with open(sys.argv[1],encoding="utf-8-sig",newline="") as f:
        # User-supplied decoded trace is not automatically authenticated as physical.
        print(json.dumps(inspect(csv.DictReader(f),int(sys.argv[2]),sys.argv[3]),indent=2))