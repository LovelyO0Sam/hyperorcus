"""W122 read-only offline count-alias audit. No hardware/device I/O.
A stable period-specific count deficit falsifies *count-stream uniformity*,
not the provenance of the deficit or a particular sensor timing mechanism.
"""
import argparse
import csv
import json
import math
import statistics as st
from pathlib import Path

MAX_ROWS=180000
MAX_SWEEPS=60
MAX_FILE=32*1024*1024
SCHEMA="ORCUS-count-alias-v1"
COLUMNS=["sweep_id","report_index","t_ns","dx","dy","ref_dx","ref_dy"]
ALPHA=0.05
TRAIN_CYCLES=8
MIN_CYCLES=32
MIN_SWEEPS=12
MIN_COUNTS=20
LIM_SPEED=.05
LIM_Y=.02

def finite_num(v):
    try:return type(v) in (float,int) and math.isfinite(v)
    except OverflowError:return False

def text_present(meta,k):
    return isinstance(meta.get(k),str) and bool(meta[k].strip())

def num_range(meta,k,lo,hi):
    v=meta.get(k)
    return finite_num(v) and lo<=v<=hi

def blank():
    return dict(schema=SCHEMA,qualified=False,sensorlock_verified=False,
                optical_phase_verified=False,physical_latency_measured=False,
                frame_rate_measured=False,mechanism_identified=False,
                no_aliasing_proven=False,reasons=[])

def meta_errors(m):
    if not isinstance(m,dict):return ["metadata must be a JSON object"]
    errs=[]
    for k,v in {
        "schema":SCHEMA,"units":"ns","measurement_point":"individual_usb_data_payload",
        "reference_units":"physical_displacement_calibrated_to_counts",
        "complete_report_stream":True,"includes_zero_reports":True,
        "signed_xy":True,"reference_common_clock":True,"reference_same_report_window":True,
        "independently_calibrated":True,"independent_sweep_starts":True,
        "predeclared_analysis":True,"no_saturation":True,"no_direction_reversal":True,
        "constant_speed_mechanical_fixture":True,"no_host_coalescing":True,
    }.items():
        a=m.get(k)
        if type(a)!=type(v) or a!=v:errs.append(k+" not established")
    if m.get("source_kind") not in ("synthetic","controlled_mechanical"):
        errs.append("source must be explicitly synthetic or controlled mechanical")
    for k in ("device_identity","firmware_identity","fixture_identity",
              "reference_calibration_id","bus_timestamp_method","acquisition_record_id"):
        if not text_present(m,k):errs.append(k+" missing")
    rate=m.get("polling_hz")
    if type(rate)!=int or rate not in (1000,2000,4000,8000):
        errs.append("polling_hz must be measured/declared 1000/2000/4000/8000")
    else:
        t=1e9/rate
        if not num_range(m,"bus_interval_tolerance_ns",1,min(2500,t*.05)):
            errs.append("invalid bus grid tolerance")
        if not num_range(m,"reference_alignment_uncertainty_ns",0,min(2500,t*.02)):
            errs.append("reference/USB alignment uncertainty missing or too large")
        if num_range(m,"bus_interval_tolerance_ns",1,min(2500,t*.05)):
            if not num_range(m,"timestamp_uncertainty_ns",0,m["bus_interval_tolerance_ns"]/2):
                errs.append("timestamp uncertainty must fit the interval tolerance")
    if not num_range(m,"reference_displacement_uncertainty_counts",0,100):
        errs.append("reference displacement calibration uncertainty missing")
    if not num_range(m,"report_quantization_bound_counts",1,100):
        errs.append("report interval quantization bound must be >=1 count")
    if not num_range(m,"meaningful_deficit_fraction",.02,.8):
        errs.append("predeclared meaningful effect threshold outside .02.. .8")
    if m.get("source_kind")=="controlled_mechanical":
        for k in ("timestamp_uncertainty_ns","reference_alignment_uncertainty_ns",
                  "reference_displacement_uncertainty_counts"):
            if not finite_num(m.get(k)) or m[k]<=0:
                errs.append(k+" physical capture needs a positive measured uncertainty")
    periods=m.get("periods_reports")
    if not isinstance(periods,list) or not periods or len(periods)>63 or any(type(p)!=int or not 2<=p<=64 for p in periods) or len(set(periods))!=len(periods):
        errs.append("predeclared unique integer candidate periods 2..64 required")
    ss=m.get("sweep_ids")
    if not isinstance(ss,list) or not MIN_SWEEPS<=len(ss)<=MAX_SWEEPS or any(not isinstance(s,str) or not s.strip() for s in ss) or len(set(ss))!=len(ss):
        errs.append("12..60 unique preregistered independent sweep IDs required")
    return errs

def parse_rows(rows,expected):
    """Exact input order; no sorted/repaired timestamps or silently discarded rows."""
    by={s:[] for s in expected}
    previous_sweep=-1
    count=0
    for r in rows:
        count+=1
        if count>MAX_ROWS:raise ValueError(f"maximum {MAX_ROWS} rows")
        if not isinstance(r,dict) or set(r)!=set(COLUMNS) or any(r[k] is None for k in COLUMNS):
            raise ValueError("invalid or missing CSV field")
        sid=r["sweep_id"]
        if sid not in by:raise ValueError("unexpected sweep ID")
        idx=expected.index(sid)
        if idx<previous_sweep:raise ValueError("sweeps are not in preregistered order")
        previous_sweep=idx
        try:
            i,t,dx,dy=(int(r[k]) for k in ("report_index","t_ns","dx","dy"))
            rx,ry=(float(r[k]) for k in ("ref_dx","ref_dy"))
        except (ValueError,TypeError):raise ValueError("malformed numeric report") from None
        if i!=len(by[sid]):raise ValueError(f"{sid}: missing, duplicate or reordered report index")
        if t<0 or t>10**21 or abs(dx)>32768 or abs(dy)>32768 or not all(map(math.isfinite,(rx,ry))) or abs(rx)>32768 or abs(ry)>32768:
            raise ValueError(f"{sid}: invalid timestamp, signed counts or reference")
        if by[sid] and t<=by[sid][-1][0]:raise ValueError(f"{sid}: duplicate/backward report timestamp")
        by[sid].append((t,dx,dy,rx,ry))
    return by

def prepare(rows,m,sid):
    n=len(rows)
    need=max(1024,MIN_CYCLES*max(m["periods_reports"]))
    if n<need:raise ValueError(f"{sid}: {n} rows, need {need} continuous reports")
    period=10**9/m["polling_hz"]
    tol=m["bus_interval_tolerance_ns"]
    if any(abs(b[0]-a[0]-period)>tol for a,b in zip(rows,rows[1:])):
        raise ValueError(f"{sid}: incomplete or irregular bus report stream")
    direction=1 if st.median(r[3] for r in rows)>0 else -1
    xs=[direction*r[3] for r in rows]
    med=st.median(xs)
    if med<MIN_COUNTS:raise ValueError(f"{sid}: <{MIN_COUNTS} reference counts/report; quantization/low speed confound")
    if any(x<=0 or abs(x-med)>LIM_SPEED*med for x in xs):
        raise ValueError(f"{sid}: physical speed is not constant within +/-5% per report")
    if any(abs(r[4])>LIM_Y*med for r in rows):
        raise ValueError(f"{sid}: reference trajectory is not along X (2% Y limit)")
    if any(r[1] in (-32768,32767,32768) or r[2] in (-32768,32767,32768) for r in rows):
        raise ValueError(f"{sid}: count range endpoint may be saturation")
    # Allow count noise (including negative/zero counts); never discard an outlier.
    # Large systematic loss is independently visible, not classified as alias.
    res=[(direction*r[1]-x)/med for x,r in zip(xs,rows)]
    mean_bias=sum(res)/n
    # Difference of two bounded errors; per-interval quantization may be one
    # whole count because the reported displacement is a difference of positions.
    # Alignment adds at most 2 boundary errors at measured max fixture speed.
    alignment=(2*m["reference_alignment_uncertainty_ns"])/period*max(xs)
    bound=2*(m["report_quantization_bound_counts"]+
             m["reference_displacement_uncertainty_counts"]+alignment)/med
    return res,dict(sweep_id=sid,rows=n,reference_counts_median=med,
                    reference_speed_max_fractional_deviation=max(abs(x-med)/med for x in xs),
                    mean_count_bias_fraction=mean_bias,zero_x_reports=sum(r[1]==0 for r in rows),
                    report_y_abs_median=st.median(abs(r[2]) for r in rows),
                    contrast_uncertainty_fraction=bound)

def contrast_series(res,p):
    """Non-overlapping full report cycles, fixed phase indices. Each contrast is
    the other phases' mean minus the nominated phase. No overlapping cycles."""
    cycles=len(res)//p
    groups=[[] for _ in range(p)]
    for i in range(cycles):
        v=res[i*p:(i+1)*p]
        s=sum(v)
        for g,x in enumerate(v):
            groups[g].append((s-p*x)/(p-1))
    return groups

def evaluate(res,p,bound):
    groups=contrast_series(res,p)
    cycles=len(groups[0])
    selected=max(range(p),key=lambda g:st.median(groups[g][:TRAIN_CYCLES]))
    cut=TRAIN_CYCLES+(cycles-TRAIN_CYCLES)//2
    one=[st.median(g[TRAIN_CYCLES:cut]) for g in groups]
    two=[st.median(g[cut:]) for g in groups]
    # Lower score requires the nominated phase to recur in *both* holdout halves.
    # Upper score deliberately considers every phase and both halves; a poor
    # training choice cannot masquerade as evidence of no detectable dip.
    return dict(training_phase=selected,validation_cycles=cycles-TRAIN_CYCLES,
                holdout_a_fraction=one[selected],holdout_b_fraction=two[selected],
                persistent_lower=min(one[selected],two[selected])-bound,
                any_phase_upper=max(max(one),max(two))+bound,
                all_phase_max_fraction=max(max(one),max(two)),
                ignored_tail_reports=len(res)%p)

def binomial_tail(n,k):
    """Exact P(Bin(n,1/2)>=k)."""
    return sum(math.comb(n,j) for j in range(k,n+1))/2**n

def interval_rank(n,m,alpha=ALPHA):
    # Distribution-free order-statistic two-sided median interval, Bonferroni
    # across candidate periods and two tails. Independent sweeps, not rows.
    k=0
    for i in range(1,(n+1)//2+1):
        if 2*binomial_tail(n,n-i+1)*m<=alpha:k=i
        else:break
    return k

def analyze(m,rows):
    out=blank()
    out["reasons"]=meta_errors(m)
    if out["reasons"]:return out
    out.update(source_kind=m["source_kind"],device_identity=m["device_identity"],
               firmware_identity=m["firmware_identity"],scope="report-count aliasing only",
               independence_is_declared_not_proven=True,
               threshold_fraction=m["meaningful_deficit_fraction"],
               alpha_familywise=ALPHA,periods_reports=m["periods_reports"])
    try:
        by=parse_rows(rows,m["sweep_ids"])
        prep=[prepare(by[s],m,s) for s in m["sweep_ids"]]
    except ValueError as e:
        out["reasons"].append(str(e))
        return out
    out["sweeps"]=[d for _,d in prep]
    threshold=m["meaningful_deficit_fraction"]
    n=len(prep)
    periods=m["periods_reports"]
    rank=interval_rank(n,len(periods))
    if not rank:
        out["reasons"].append("independent sweep count cannot support simultaneous median bounds")
        return out
    out["qualified"]=True
    out["median_interval_order_statistic_rank"]=rank
    out["simultaneous_confidence"]=1-ALPHA
    out["independent_sweep_count"]=n
    out["total_rows"]=sum(d["rows"] for _,d in prep)
    results=[]
    for p in periods:
        runs=[]
        for res,d in prep:
            e=evaluate(res,p,d["contrast_uncertainty_fraction"])
            e["sweep_id"]=d["sweep_id"]
            runs.append(e)
        lower=sorted(r["persistent_lower"] for r in runs)[rank-1]
        upper=sorted(r["any_phase_upper"] for r in runs)[n-rank]
        pos=sum(r["persistent_lower"]>threshold for r in runs)
        neg=sum(r["any_phase_upper"]<threshold for r in runs)
        p_pos=min(1,len(periods)*2*binomial_tail(n,pos))
        p_neg=min(1,len(periods)*2*binomial_tail(n,neg))
        status=("persistent_periodic_deficit" if lower>threshold and p_pos<=ALPHA else
                "no_deficit_above_threshold_at_this_fixed_period" if upper<threshold and p_neg<=ALPHA else
                "inconclusive")
        results.append(dict(period_reports=p,period_ms=1000*p/m["polling_hz"],
                            candidate_beat_hz=m["polling_hz"]/p,
                            persistent_deficit_lower=lower,any_phase_deficit_upper=upper,
                            positive_sweeps=pos,excluding_sweeps=neg,
                            familywise_positive_p=p_pos,familywise_exclusion_p=p_neg,
                            status=status,runs=runs))
    pos=[r["period_reports"] for r in results if r["status"]=="persistent_periodic_deficit"]
    neg=[r["period_reports"] for r in results if r["status"]=="no_deficit_above_threshold_at_this_fixed_period"]
    out["results"]=results
    out["periodic_deficit_candidates"]=pos
    out["bounded_negative_periods"]=neg
    out["count_uniformity_falsified_under_declared_fixture"]=bool(pos) and m["source_kind"]=="controlled_mechanical"
    out["synthetic_positive_control"]=bool(pos) and m["source_kind"]=="synthetic"
    out["conclusion"]=("persistent period-specific count deficits observed in declared sweeps" if pos else
                      "all tested fixed-period median deficits below predeclared threshold under declared assumptions" if len(neg)==len(periods) else
                      "no uniformity conclusion; effect/noise/reference bounds or phase instability inconclusive")
    out["limitations"]=[
        "Confidence is conditional on independent, preregistered sweep replicates and correct uncertainty bounds.",
        "Periodic electrical/optical noise, transport scheduling, firmware buffering, sensor behavior and unobserved fixture error can produce similar counts.",
        "A fixed rational beat can be detected; noninteger/drifting phase, sparse transient dips, untested periods and startup may escape this test.",
        "An integer frame/report ratio and resampled noninteger frames can both look clean for arbitrary exposure phase.",
        "Counts cannot measure exposure phase, frame rate, frame-to-USB latency or establish SensorLock."
    ]
    return out

def guarded_file(path,maximum=MAX_FILE):
    p=Path(path)
    if not p.is_file() or p.stat().st_size>maximum:raise ValueError("missing or oversized input")
    return p

def load_analyze(meta,path):
    with guarded_file(meta,1024*1024).open(encoding="utf-8-sig") as f:m=json.load(f)
    with guarded_file(path).open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=COLUMNS:raise ValueError("CSV requires exact signed report/reference schema")
        return analyze(m,reader)

def audit_legacy(folder):
    """Only aggregate existing ORCUS host dispatch trace metadata. Never invent
    per-report timestamps or split batch displacement among reports."""
    out=dict(folder=Path(folder).name,qualified_for_count_alias_test=False,
             reasons=["host batch dispatch/drain times are not USB report timestamps",
                      "absolute aggregated counts lack signed per-report displacement",
                      "no independently calibrated constant-speed trajectory or matching reference"],
             sensorlock_verified=False)
    p=Path(folder)
    with guarded_file(p/"meta.txt",65536).open(encoding="utf-8-sig") as f:
        meta=dict(s.rstrip("\r\n").split("=",1) for s in f if "=" in s)
    out.update(capture_status=meta.get("status","unknown"),
               mode=meta.get("mode","unknown"),nominal_rate=meta.get("nominal_rate"),
               foreground=meta.get("foreground","unknown"),timing=meta.get("timing"))
    counts=0;total=0;multi=0;largest=0;moving=0
    with guarded_file(p/"host-batches.csv").open(encoding="utf-8-sig",newline="") as f:
        c=csv.DictReader(f)
        for r in c:
            counts+=1
            if counts>MAX_ROWS:raise ValueError("legacy trace row limit")
            e=int(r["events"]);z=int(r["nonzero_motion"])
            if e<1 or z<0 or z>e:raise ValueError("legacy trace inconsistent batch counts")
            total+=e;moving+=z;multi+=e>1;largest=max(e,largest)
    out.update(rows=counts,reported_events=total,nonzero_motion_events=moving,
               multiple_event_batches=multi,largest_batch=largest,
               rows_match_metadata=counts==int(meta.get("batch_count","-1")))
    if meta.get("status")!="complete":out["reasons"].append("capture status is not complete")
    if not counts:out["reasons"].append("no recorded events")
    if multi:out["reasons"].append("multiple events share a host batch; loss of individual timestamps")
    return out

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="mode",required=True)
    a=sub.add_parser("analyze");a.add_argument("metadata");a.add_argument("csv")
    b=sub.add_parser("audit-legacy");b.add_argument("folders",nargs="+")
    ap.add_argument("-o","--output")
    args=ap.parse_args()
    try:
        if args.mode=="analyze":r=load_analyze(args.metadata,args.csv)
        else:r={"analysis":"legacy host batches only","captures":[audit_legacy(p) for p in args.folders],"qualified_count_alias_captures":0}
    except (OSError,ValueError,KeyError,TypeError,csv.Error) as e:
        r=blank();r["reasons"].append(str(e))
    s=json.dumps(r,indent=2,allow_nan=False)
    if args.output:
        with Path(args.output).open("x",encoding="utf-8") as f:f.write(s+"\n")
    else:print(s)
    if args.mode=="analyze" and not r.get("qualified"):return 2
    if "reasons" in r and not r.get("qualified",False):return 2
    return 0

if __name__=="__main__":
    raise SystemExit(main())

