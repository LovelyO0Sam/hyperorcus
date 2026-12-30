"""W142: separate native recipe confounding from descriptive optical-period fits.

Reads the pinned existing HY41/W121 evidence plus an explicitly supplied JSON
dataset, if requested. No firmware, device I/O, commands, or writes. Results
never establish hardware authorization, exposure control, or a safe actuator.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import hashlib
import json
import math
from pathlib import Path
import re
import sys

LAB = Path(__file__).resolve().parent
RESEARCH = LAB.parent
PINS = {
    "HY41-FRAME-LAB/native-w134-audit.json": "1e81c98b61557d7ac74a8231eb70e56214d15b7d4de7ca8fc8ede647c7d68b4f",
    "HY41-FRAME-LAB/hy41-evidence.json": "7c7280c62b6ec20600963986736565c91ef884b61df7a0862acfb04581d05e66",
    "W121-LAB/example_report.json": "a9235cd44456acd5fd684930e7f692a0df5fb728e46caf94a5fa2dd851beb258",
    "W121-LAB/capture-template.json": "5af61396348f2bedefb38b8befbccc2d992496c50cf8029fac256d9af153305e",
}
W134 = "345e7f4c8359bb689df257109a282a0c5b4edbb2323d905c3e79ef5aeb606620"
STUBS = ("stub_0x00", "stub_0xA5", "stub_0xFF")
SUMMARY_FIELDS = ("slow_0653_writes", "fast_0662_writes", "rest_0040_writes", "msync_0D48_writes")
CONTEXT_FIELDS = ("link", "polling_hz", "profile", "surface", "motion_state", "power_state",
                  "temperature_band", "other_settings_fingerprint", "measurement_chain_id")
CATEGORIES = ("orcus_external", "reference_board", "synthetic")
HEX64 = re.compile("[0-9a-fA-F]{64}")
VERSION = "w142-period-audit-v1"

def require(ok, message):
    if not ok:
        raise ValueError(message)

def unique_pairs(pairs):
    out = {}
    for k, v in pairs:
        require(k not in out, "duplicate JSON key: " + k)
        out[k] = v
    return out

def parse_json(data):
    def reject_const(value):
        raise ValueError("non-finite JSON value " + value)
    return json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique_pairs, parse_constant=reject_const)

def pinned(name):
    path = RESEARCH / name
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == PINS[name], "pinned evidence changed: " + name)
    return parse_json(data)

def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()

def native_record(w):
    p = w["p_0742_writes"]
    if not p:
        return None
    require(len(p) == 1 and w["bracket_0740"] is not None,
            "native summary outside audited one-P bracket convention")
    bracket = w["bracket_0740"]
    seq = []
    final = {}
    masked = 0
    for op in bracket["inside_writes"]:
        key = op["page"], op["reg"]
        if key == ("07", "42"):
            masked += 1
            seq.append((*key, "P-masked"))
        else:
            seq.append((*key, op["value"]))
            if op["reg"] != "7F":  # bank-selection commands not a final setting
                final[key] = op["value"]
    require(masked == 1, "native summary missing unique P write")
    summary = tuple(tuple(w[k]) for k in SUMMARY_FIELDS)
    return {"p": int(p[0],16), "seq": tuple(seq), "final": final, "summary": summary,
            "opaque": digest([bracket["open"], bracket["close"], seq, summary, w["ops"], w["writes"], w["reads"]])}

def audit_native(data):
    require(data["images"]["w134"] == W134 and data["all_sensor_traces_identical"] is True,
            "unexpected native evidence identity")
    rows = {s: {} for s in STUBS}
    for case in data["cases"]:
        entry = case["entry"]
        require(entry not in rows[STUBS[0]], "duplicate native entry")
        for stub in STUBS:
            rows[stub][entry] = native_record(case[stub]["w134"])
    comparisons = {}
    link = {}
    for entry in rows[STUBS[0]]:
        rr = [rows[stub][entry] for stub in STUBS]
        if all(r is None for r in rr):
            continue
        require(all(r is not None for r in rr) and len({r["p"] for r in rr}) == 1,
                "native P differs across replay stubs")
        # Opaque observed trace label is not an assertion of actual sensor state.
        link[entry] = {"observed_p":rr[0]["p"], "non_p_trace_label":digest([r["opaque"] for r in rr])}
    for stub in STUBS:
        table = {}
        vals = [(n,r) for n,r in rows[stub].items() if r is not None]
        for (n1,a),(n2,b) in combinations(vals,2):
            if a["p"] == b["p"]:
                continue
            key = "/".join(str(x) for x in sorted((a["p"],b["p"])))
            rec = table.setdefault(key, dict(pairs=0, same_ordered_bracket=0, same_other_last_write_map=0,
                      same_summary=0, minimum_shared_other_changed=None, minimum_other_key_presence_diff=None,
                      same_dispatch_family_pairs=0, same_family_minimum_shared_other_changed=None))
            rec["pairs"] += 1
            rec["same_ordered_bracket"] += int(a["seq"] == b["seq"])
            rec["same_other_last_write_map"] += int(a["final"] == b["final"])
            rec["same_summary"] += int(a["summary"] == b["summary"])
            shared = a["final"].keys() & b["final"].keys()
            changed = sum(a["final"][k] != b["final"][k] for k in shared)
            presence = len(a["final"].keys() ^ b["final"].keys())
            def update_min(field,value):
                prev = rec[field]
                rec[field] = value if prev is None else min(prev,value)
            update_min("minimum_shared_other_changed",changed)
            update_min("minimum_other_key_presence_diff",presence)
            if n1.startswith("dispatch_") and n2.startswith("dispatch_") and n1.split("_")[1] == n2.split("_")[1]:
                rec["same_dispatch_family_pairs"] += 1
                update_min("same_family_minimum_shared_other_changed",changed)
        comparisons[stub] = table
    return {"evidence_kind":"saved offline native replay; SPI read stubs, no physical periods",
            "image_sha256":data["images"]["w134"], "entries_per_stub":len(data["cases"]),
            "entries_with_one_p":len(link), "entries_without_p":len(data["cases"])-len(link),
            "native_runs_both_images":data["native_runs"],
            "per_stub_cross_value_comparisons":comparisons,
            "total_cross_value_pairs_across_stubs":sum(r["pairs"] for t in comparisons.values() for r in t.values()),
            "equal_masked_bracket_count":sum(r["same_ordered_bracket"] for t in comparisons.values() for r in t.values()),
            "equal_other_last_write_map_count":sum(r["same_other_last_write_map"] for t in comparisons.values() for r in t.values()),
            "equal_summary_count":sum(r["same_summary"] for t in comparisons.values() for r in t.values()),
            "trace_labels_not_device_states":link,
            "physical_period_observations":0,
            "limitation":"Last-write maps are incomplete observed writes, not live state; different maps prove a recipe difference, equal maps would not prove full runtime equivalence. Stubs are not independent physical captures."}

def number(x,low,high):
    return type(x) in (float,int) and low <= x <= high and math.isfinite(x)

def label(x):
    return (isinstance(x,str) and 0 < len(x.strip()) <= 2048
            and x.strip().lower() not in ("unknown","unverified","n/a","none","replace","unspecified","null"))

def sha_label(x):
    return isinstance(x,str) and bool(HEX64.fullmatch(x))

def fit(levels):
    # Equal weight per distinct P; independent repeats within P contribute
    # to a run-level mean and conservative uncertainty, not sample count.
    require(len(levels) >= 2 and len({x for x,_,_ in levels}) == len(levels), "distinct fit levels")
    n = len(levels)
    pbar = sum(x for x,_,_ in levels)/n
    sxx = sum((x-pbar)**2 for x,_,_ in levels)
    w = [(x-pbar)/sxx for x,_,_ in levels]
    intercept_w = [1/n-pbar*z for z in w]
    k = sum(z*y for z,(_,y,u) in zip(w,levels))
    b = sum(z*y for z,(_,y,u) in zip(intercept_w,levels))
    ub_k = sum(abs(z)*u for z,(_,y,u) in zip(w,levels))
    ub_b = sum(abs(z)*u for z,(_,y,u) in zip(intercept_w,levels))
    rms = math.sqrt(sum((y-k*x-b)**2 for x,y,_ in levels)/n)
    return {"descriptive_slope_us_per_p":k,"descriptive_intercept_us":b,
            "level_mean_residual_rms_us":rms, "distinct_training_levels":n,
            "lack_of_fit_df":n-2,
            "slope_worst_case_bound_us_per_p":ub_k,"intercept_worst_case_bound_us":ub_b,
            "bounds_method":"sum absolute coefficient weights times conservative level bounds, no independence or confidence-level claim",
            "two_level_line_is_exact_interpolation":n==2}

def estimate(levels,x):
    n=len(levels)
    mean=sum(p for p,_,_ in levels)/n
    denom=sum((p-mean)**2 for p,_,_ in levels)
    w=[1/n+(x-mean)*(p-mean)/denom for p,_,_ in levels]
    return sum(z*y for z,(_,y,u) in zip(w,levels)),sum(abs(z)*u for z,(_,y,u) in zip(w,levels))

def validate(row,native):
    errors=[]
    def check(ok,text):
        if not ok: errors.append(text)
    if not isinstance(row,dict):
        return ["row must be object"],None
    for key in ("sample_id","acquisition_id","device_instance","capture_evidence"):
        check(label(row.get(key)), "missing "+key)
    for key in ("raw_trace_sha256","w121_report_sha256","firmware_sha256"):
        check(sha_label(row.get(key)), "missing or malformed "+key)
    kind=row.get("source_kind")
    check(kind in CATEGORIES,"unrecognized source_kind")
    check(row.get("split") in ("train","heldout"),"split missing")
    p=row.get("p")
    check(type(p) is int and 0<=p<=255,"P missing or invalid")
    ctx=row.get("context")
    if not isinstance(ctx,dict): ctx={}
    check(set(ctx)==set(CONTEXT_FIELDS),"context fields missing or unknown")
    for name in CONTEXT_FIELDS:
        value=ctx.get(name)
        check(number(value,1,1000000) if name=="polling_hz" else label(value),"missing context: "+name)
    opt=row.get("period")
    if not isinstance(opt,dict):opt={}
    med,mn,mx=(opt.get(k) for k in ("median_us","min_us","max_us"))
    valid_period=all(number(x,1e-6,1e6) for x in (med,mn,mx))
    check(opt.get("unit")=="us" and valid_period and mn<=med<=mx,"missing/invalid period or units")
    check(type(opt.get("intervals")) is int and opt["intervals"]>=200,"fewer than 200 intervals in independent capture")
    check(type(opt.get("short_intervals")) is int and opt["short_intervals"]==0 and
          type(opt.get("long_intervals")) is int and opt["long_intervals"]==0,"short/long intervals missing or nonzero")
    check(opt.get("continuous") is True and opt.get("role") in ("active","reference"),"not declared continuous active/reference capture")
    c=row.get("calibration")
    if not isinstance(c,dict):c={}
    for name in ("optical_clock_id","measurement_evidence","marker_definition"):
        check(label(c.get(name)),"missing calibration "+name)
    check(c.get("source")=="optical_pulse","not observed optical pulse")
    check(c.get("documented") is True and c.get("resolution_timewalk_included") is True and
          c.get("waveform_and_dark_control") is True and c.get("positive_reference_checked") is True,
          "calibration/quality flags incomplete")
    edge,ppm=c.get("per_edge_bound_ns"),c.get("clock_scale_bound_ppm")
    check(number(edge,0,1e6) and number(ppm,0,1e6),"period measurement uncertainty missing or invalid")
    mapping=c.get("exposure_mapping")
    check(mapping in ("unverified","independently_documented"),"mapping status missing")
    if mapping=="independently_documented":
        check(label(c.get("mapping_evidence")),"missing independent mapping evidence")
    opaque="self-described non-P context only"
    if kind=="orcus_external":
        check(row.get("firmware_sha256")==W134,"not pinned W134")
        entry=row.get("native_entry")
        ref=native.get(entry) if isinstance(entry,str) else None
        check(ref is not None and ref["observed_p"]==p,"observed native recipe/P binding missing or inconsistent")
        check(label(row.get("native_binding_evidence")),"native recipe binding evidence missing")
        if ref is not None:opaque=ref["non_p_trace_label"]
    if errors:return errors,None
    # Constant marker time offset cancels in an interval, but each endpoint
    # can have bounded time-walk/quantization error, and timebase scale need
    # not cancel. Do not divide these or within-run variation by sqrt(N).
    bound=max(med-mn,mx-med)+2*edge/1000+mx*ppm/1e6
    key=(kind,row["device_instance"],row["firmware_sha256"],opaque,
         c["optical_clock_id"],c["marker_definition"],mapping,
         *(ctx[name] for name in CONTEXT_FIELDS))
    return [],dict(p=p,period=med,bound=bound,key=key,split=row["split"],id=row["sample_id"],
                   acquisition=row["acquisition_id"],trace=row["raw_trace_sha256"].lower())

def audit_dataset(data,native):
    require(isinstance(data,dict) and data.get("format")==VERSION,"unknown dataset format")
    rr=data.get("rows")
    require(isinstance(rr,list) and len(rr)<=1000,"rows missing or over limit")
    prepared=[];invalid=[]
    for index,row in enumerate(rr):
        errors,rec=validate(row,native)
        if errors:invalid.append({"index":index,"reason":errors})
        else:prepared.append(rec)
    for key in ("id","acquisition","trace"):
        count=Counter(r[key] for r in prepared)
        if any(v>1 for v in count.values()):
            invalid.append({"reason":["duplicate "+key+"; not independent train/held-out evidence"]})
    result={"metadata_self_reported_not_authenticated":True,"rows":len(rr),"invalid":invalid,
            "groups":[],"never_authorizes_actuator":True,"sensorlock_verified":False,
            "frame_sync_verified":False,"hardware_verified":False}
    # Fail closed rather than silently dropping inconvenient bad captures.
    if invalid:
        result["fit_status"]="blocked_by_data_quality"
        return result
    predeclared=data.get("split_declared_before_data") is True and label(data.get("analysis_plan_evidence"))
    result["split_declared_before_data_self_reported"]=predeclared
    strata=defaultdict(list)
    for row in prepared:strata[row["key"]].append(row)
    result["strata_count"]=len(strata)
    for key,group in strata.items():
        train=defaultdict(list);hold=[]
        for row in group:
            if row["split"]=="train":train[row["p"]].append(row)
            else:hold.append(row)
        g={"source_kind":key[0],"device_instance":key[1],"opaque_recipe_trace":key[3],
           "exposure_mapping_self_reported":key[6],"context":dict(zip(CONTEXT_FIELDS,key[7:])),
           "training_independent_counts":{str(p):len(records) for p,records in sorted(train.items())},
           "heldout_independent_counts":dict(Counter(str(h["p"]) for h in hold)),
           "observed_P_levels":sorted({r["p"] for r in group}),"fit":None,"heldout":[]}
        if len(train)<2:
            g["status"]="no_within_context_two_level_fit"
            result["groups"].append(g);continue
        levels=[]
        for p,records in sorted(train.items()):
            avg=sum(r["period"] for r in records)/len(records)
            bound=max(abs(r["period"]-avg)+r["bound"] for r in records)
            levels.append((p,avg,bound))
        g["level_summaries"]=[dict(p=p,mean_optical_period_us=y,bound_us=u) for p,y,u in levels]
        g["fit"]=fit(levels)
        for h in hold:
            pred,ub=estimate(levels,h["p"])
            error=abs(h["period"]-pred)
            g["heldout"].append(dict(sample_id=h["id"],p=h["p"],novel_level=h["p"] not in train,
                 absolute_error_us=error,prediction_bound_us=ub,observation_bound_us=h["bound"],
                 compatible_with_descriptive_line=error<=ub+h["bound"]))
        novel=Counter(v["p"] for v in g["heldout"] if v["novel_level"])
        adequate_repeats=all(len(v)>=2 for v in train.values())
        if not (predeclared and adequate_repeats and any(n>=2 for n in novel.values())):
            g["status"]="descriptive_only_missing_predeclared_independent_repeats_or_novel_holdout"
        elif any(not v["compatible_with_descriptive_line"] for v in g["heldout"]):
            g["status"]="descriptive_line_refuted_by_heldout_bound"
        else:
            g["status"]="descriptive_line_not_refuted_in_sampled_context_only"
        result["groups"].append(g)
    result["fit_status"]="descriptive_strata_only"
    return result

def baseline():
    native=audit_native(pinned("HY41-FRAME-LAB/native-w134-audit.json"))
    hy=pinned("HY41-FRAME-LAB/hy41-evidence.json")
    w=pinned("W121-LAB/example_report.json")
    template=pinned("W121-LAB/capture-template.json")
    optical = []
    for s in w["segments"]:
        o=s["optical_period"]
        optical.append(dict(id=s["id"],role=s["role"],continuous=s["continuous"],
                            median_us=(o.get("intervals") or {}).get("median_us"),
                            short=o.get("short_intervals"),long=o.get("long_intervals")))
    return {"native":native,
            "HY41_existing_fit":hy["fit_frame_model_selftest"],
            "two_points_interpolation_dof":0,
            "W121_existing_fixture":{"capture_kind":w["capture_kind"],"device":w["device"],
              "fixture_optical_summaries":optical,"template_capture_kind":template["capture_kind"],
              "template_calibration_status":template["calibration"]["status"],
              "template_exposure_mapping_status":template["exposure_mapping"]["status"],
              "missing_for_identification":["native recipe/P binding and non-P context","independent acquisition/trace identity",
                "period-specific calibrated scale and per-edge error bounds","predeclared train/held-out partition"]},
            "physical_period_observations_ORCUS":0,"sensorlock_verified":False,"frame_sync_verified":False,
            "hardware_verified":False,"device_accessed":False,"actuator_allowed":False}

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset",type=Path,help="explicit JSON file; see schema and template in this lab")
    args=parser.parse_args(argv)
    try:
        out=baseline()
        if args.dataset:
            require(args.dataset.stat().st_size<=2*1024*1024,"dataset too large")
            out["dataset"]=audit_dataset(parse_json(args.dataset.read_bytes()),out["native"]["trace_labels_not_device_states"])
        print(json.dumps(out,indent=2,allow_nan=False))
        return 0 if not out.get("dataset",{}).get("invalid") else 1
    except (OSError,ValueError,KeyError,TypeError,RecursionError) as e:
        print(json.dumps({"error":str(e),"actuator_allowed":False,"sensorlock_verified":False}),file=sys.stderr)
        return 1
if __name__=="__main__":
    sys.exit(main())
