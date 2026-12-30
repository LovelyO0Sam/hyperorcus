"""Offline data-only evidence for report-window alternation, never optical proof.
Each row has t_us=actual bus report time, dx_counts=reported motion in counts,
and ref_delta_counts=independently measured displacement over that report interval
using an external controlled-motion reference. Missing/duplicate reports invalidate
the regular-grid diagnostic. No HID, sensor registers, or hardware I/O.
"""
import math, statistics as st, csv, json, sys
def inspect(rows,period_us=125,quantization_counts=1,external_ref=True):
    rows=list(rows)
    out=dict(sensorlock_verified=False,source="controlled external displacement" if external_ref else "unverified",
             count=len(rows),candidate_periods=[],regular_grid=False)
    if not external_ref or len(rows)<128:return out
    parsed=[(float(r["t_us"]),float(r["dx_counts"]),float(r["ref_delta_counts"])) for r in rows]
    if any(not all(math.isfinite(v) for v in r) for r in parsed):raise ValueError("nonfinite trace")
    if any(abs(b[0]-a[0]-period_us)>2 for a,b in zip(parsed,parsed[1:])):return out
    if quantization_counts<=0:raise ValueError("bad quantization")
    out["regular_grid"]=True
    residual=[d-ref for t,d,ref in parsed]
    out["residual_rms_counts"]=(sum(v*v for v in residual)/len(residual))**.5
    # Repeat separately in four time blocks; require the same ordering and
    # a group median spread greater than two integer quantization steps.
    for n in range(2,9):
        groups=[[residual[i] for i in range(len(residual)) if i%n==g] for g in range(n)]
        med=[st.median(g) for g in groups]
        spread=max(med)-min(med)
        block=len(residual)//4
        blocks=[]
        for j in range(4):
            vals=[st.median([residual[i] for i in range(j*block,(j+1)*block) if i%n==g]) for g in range(n)]
            blocks.append(vals)
        high=med.index(max(med));low=med.index(min(med))
        stable=all(v[high]-v[low]>2*quantization_counts for v in blocks)
        if spread>2*quantization_counts and stable:
            out["candidate_periods"].append(dict(reports=n,spread_counts=spread,group_medians=med))
    out["alternating_report_window_candidate"]=bool(out["candidate_periods"])
    # A clean displacement trace is negative evidence only for this specific
    # alternating-window test; distinct exposure phase models can look identical.
    return out
if __name__=="__main__":
    with open(sys.argv[1],encoding="utf-8-sig",newline="") as f:
        print(json.dumps(inspect(csv.DictReader(f)),indent=2))