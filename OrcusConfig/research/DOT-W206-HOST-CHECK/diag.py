"""W206 ordinary host diagnostics. No firmware or control operations."""
import argparse
import hashlib
import json
import math
import sys
import time
from pathlib import Path

FIELDS = ("frames", "decoded", "callbacks", "errors")
PIN = "3dc115aaae49f47663953d1fcfaa847297721ac5d68489f843411aade89dc374"

class EvidenceError(ValueError):
    pass

def u(value, maximum, name):
    if type(value) is not int or not 0 <= value <= maximum:
        raise EvidenceError("invalid " + name)
    return value

def number(x, name):
    if type(x) not in (float, int) or not math.isfinite(x):
        raise EvidenceError("invalid " + name)
    return x

def state(s):
    if not isinstance(s, dict):
        raise EvidenceError("expected stats object")
    for k in FIELDS:
        u(s.get(k), 0xffffffff, k)
    for k in ("mode", "pending"):
        u(s.get(k), 255, k)
    return s

def window(first, last, elapsed, bounds=None, *, all_samples=None):
    first, last = state(first), state(last)
    seq = [first, last] if all_samples is None else all_samples
    issues = set()
    if number(elapsed, "elapsed time") <= 0:
        raise EvidenceError("non-positive elapsed time")
    if any(s["mode"] != 3 for s in seq):
        issues.add("inactive_sample")
    for a,b in zip(seq,seq[1:]):
        for k in FIELDS:
            if b[k] < a[k]:
                issues.add("counter_decreased_reset_or_wrap:" + k)
    if bounds is not None and bounds[0] <= 0:
        issues.add("overlapping_time_windows")
    result = dict(status="inconclusive" if issues else "observed",
                  reasons=sorted(issues), seconds=elapsed,
                  frames_hz=None, decoded_hz=None, callbacks_hz=None,
                  counters=None, pending_accounted_residual=None,
                  firmware_version="unknown", exposure_lock="not_measured",
                  usb_report_rate_hz=None, reset_epoch="not_exported")
    if issues:
        return result
    d = {k:last[k]-first[k] for k in FIELDS}
    result["counters"] = d
    for k in FIELDS[:3]:
        result[k+"_hz"] = round(d[k] / elapsed, 3)
    residual = d["frames"]-d["decoded"]+first["pending"]-last["pending"]
    result["pending_accounted_residual"] = residual
    if residual < 0:
        result["reasons"].append("negative_residual_not_a_reject_count")
    if d["frames"] == 0 or d["callbacks"] == 0:
        result["reasons"].append("no_observed_progress")
    if d["errors"]:
        result["reasons"].append("errors_increased")
    # Read windows bound sample time; their rates are NOT a latency measurement.
    if bounds is not None:
        result["frame_hz_bounds"] = [d["frames"]/bounds[1],d["frames"]/bounds[0]]
    return result

def analyze(rows):
    if not isinstance(rows,list) or len(rows)<2:
        raise EvidenceError("at least two bounded samples required")
    ss=[]
    for row in rows:
        if not isinstance(row,dict):
            raise EvidenceError("invalid sample")
        lo,hi=number(row.get("before"),"before"), number(row.get("after"),"after")
        if hi < lo:
            raise EvidenceError("read window reversed")
        ss.append((lo,hi,state(row.get("stats"))))
    for a,b in zip(ss,ss[1:]):
        if b[0]<a[1]:
            raise EvidenceError("read windows overlap or run backwards")
    a,b=ss[0],ss[-1]
    dt=(b[0]-a[0]+b[1]-a[1])/2
    if dt<=0:
        raise EvidenceError("sample times not separable")
    result=window(a[2],b[2],dt,(b[0]-a[1],b[1]-a[0]),all_samples=[x[2] for x in ss])
    result["samples"]=len(rows)
    return result

def inspect_monitor(obj):
    if isinstance(obj, dict) and "samples" in obj and isinstance(obj["samples"],list):
        return analyze(obj["samples"])
    if isinstance(obj,list):
        return analyze(obj)
    if isinstance(obj,dict) and isinstance(obj.get("interval"),dict):
        # Never trust legacy computed rates or rejection counts; raw endpoints only.
        r=window(obj["start"],obj["finish"],obj["interval"]["seconds"])
        r["timing"]="legacy_rounded_elapsed_only"
        r["samples"]=2
        return r
    raise EvidenceError("expected sampled trace or original monitor JSON")

def read_timed(get, clock):
    lo=clock(); s=state(get()); hi=clock()
    if hi<lo:
        raise EvidenceError("clock reversed")
    return {"before":lo,"after":hi,"stats":s}

def collect(get, seconds, clock=time.perf_counter, sleep=time.sleep):
    if not 1 <= seconds <= 600:
        raise EvidenceError("seconds must be 1..600")
    first=read_timed(get,clock)
    if first["stats"]["mode"]!=3:
        raise EvidenceError("not active; no command sent")
    rows=[first]
    origin=(first["before"]+first["after"])/2
    deadline=origin+seconds
    # An initial slow read/stall must not leave the terminal sample uninitialized.
    # Take at least one further independent sample; then stop at the deadline.
    while True:
        remaining=deadline-clock()
        if remaining>0:
            sleep(min(1.0,remaining))
        row=read_timed(get,clock)
        rows.append(row)
        if row["stats"]["mode"]!=3 or row["after"]>=deadline:
            break
    return {"summary":analyze(rows),"samples":rows}

def describe(s):
    return {"stats":state(s),"firmware_version":"unknown",
            "auto_fields_are_version_identifier":False,"exposure_lock":"not_measured"}

def wired_backend():
    # Exact known W206 RELEASE reader, not an arbitrary Python plugin.
    root=Path(__file__).resolve().parents[2]
    path=root/"release"/"W206-R38-EXPERIMENTAL"/"Tools"/"w167_diag.py"
    code=path.read_bytes()
    if hashlib.sha256(code).hexdigest()!=PIN:
        raise EvidenceError("release reader hash mismatch")
    ns={"__name__":"_w206_readonly_backend","__file__":str(path)}
    exec(compile(code,str(path),"exec"),ns)
    m=ns["Mouse"]()
    return (lambda:ns["stats"](m)), m.close

def main(argv=None, live_factory=None, clock=time.perf_counter, sleep=time.sleep):
    p=argparse.ArgumentParser(description="W206 wired logical GET stats/monitor or offline JSON. No firmware operation.")
    p.add_argument("command",choices=["stats","monitor"])
    src=p.add_mutually_exclusive_group(required=True)
    src.add_argument("--input",metavar="JSON")
    src.add_argument("--live-wired",action="store_true")
    p.add_argument("--seconds",type=int,default=10)
    a=p.parse_args(argv)
    try:
        if a.input is not None:
            obj=json.loads(Path(a.input).read_bytes())
            if a.command=="stats":
                obj=describe(obj.get("stats",obj))
            else:
                obj=inspect_monitor(obj)
        else:
            if not 1<=a.seconds<=600:
                raise EvidenceError("seconds must be 1..600")
            get,close=(live_factory or wired_backend)()
            try:
                obj=describe(get()) if a.command=="stats" else collect(get,a.seconds,clock,sleep)
            finally:
                close()
        print(json.dumps(obj,ensure_ascii=True,allow_nan=False))
        s=obj.get("summary",obj)
        return 3 if s.get("status")=="inconclusive" else 0
    except (OSError,RuntimeError,ValueError,KeyError,TypeError,AttributeError) as e:
        print("INCONCLUSIVE: "+str(e),file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
