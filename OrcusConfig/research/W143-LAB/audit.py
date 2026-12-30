"""W143 optical frame-role/payload evidence audit. Offline JSON only.

Does not infer frame roles or associate a packet to the nearest optical pulse.
All evidence labels are supplied hypotheses/records, not externally verified
hardware facts. Never grants hardware control or computes physical latency.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import sys

LAB=Path(__file__).resolve().parent
RESEARCH=LAB.parent
FORMAT="w143-role-audit-v1"
CONTEXT=("device_instance","firmware_sha256","mode","mode_state","previous_mode",
         "surface","motion_condition","link","polling_hz","marker_definition",
         "usb_endpoint","settings_fingerprint")
KINDS=("synthetic","reference_board","orcus_external")
ROLES=("tracking","nontracking","unknown")
HEX64=re.compile("[0-9a-fA-F]{64}")
CLAIMS=("context","optical_exposure_mapping","frame_role","frame_to_payload","independent_displacement")
BASELINE_PINS={
    "W121-LAB/example_report.json":"a9235cd44456acd5fd684930e7f692a0df5fb728e46caf94a5fa2dd851beb258",
    "W142-LAB/baseline-evidence.json":"748604ae2ea88e67131459dcfc7bf30d8880311143464ba1df891eba8effc136",
}

def require(ok,message):
    if not ok:raise ValueError(message)

def valid_label(value):
    return (isinstance(value,str) and 0<len(value.strip())<=2048 and
            value.strip().lower() not in ("unknown","none","n/a","unspecified","replace","null","mixed","unobserved","ambiguous","not_measured"))

def sha_label(value):return isinstance(value,str) and bool(HEX64.fullmatch(value))
def safe_num(value,lo,hi):return type(value) in (int,float) and lo<=value<=hi and math.isfinite(value)

def unique_json(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,"duplicate JSON key: "+k);d[k]=v
    return d

def parse(raw):
    def bad(value):raise ValueError("nonfinite JSON "+value)
    return json.loads(raw.decode("utf-8-sig"),object_pairs_hook=unique_json,parse_constant=bad)

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def scope_valid(scope):
    if not isinstance(scope,dict) or set(scope)!=set(CONTEXT):return False
    for k in CONTEXT:
        if k in ("previous_mode","polling_hz","firmware_sha256"):continue
        if not valid_label(scope[k]):return False
    return (sha_label(scope["firmware_sha256"]) and
            type(scope["polling_hz"]) is int and 1<=scope["polling_hz"]<=1000000 and
            scope["link"] in ("wired","wireless") and
            scope["marker_definition"] in ("leading_edge","trailing_edge","pulse_centroid","calibrated_optical_marker") and
            ((scope["mode_state"]=="stable" and scope["previous_mode"] is None) or
             (scope["mode_state"]=="transition" and valid_label(scope["previous_mode"]) and
              scope["previous_mode"]!=scope["mode"])))

def hist(values):return {str(k):v for k,v in sorted(Counter(values).items())}

def hist_valid(value):
    return isinstance(value,dict) and all(
        isinstance(k,str) and k.isascii() and k.isdigit() and 0<=int(k)<=1024 and str(int(k))==k
        and type(v) is int and v>0 for k,v in value.items())

def vector(v,integers=False):
    return isinstance(v,list) and len(v)==2 and all(safe_num(x,-1e7,1e7) and (not integers or type(x) is int) for x in v)

def audit_segment(s):
    require(isinstance(s,dict),"segment must be object")
    kind=s.get("source_kind");sc=s.get("scope")
    require(kind in KINDS,"unknown source_kind")
    require(scope_valid(sc),"unknown, incomplete or mixed scope")
    for name in ("segment_id","acquisition_id","epoch_id"):
        require(valid_label(s.get(name)),"missing "+name)
    require(sha_label(s.get("raw_trace_sha256")),"missing raw trace identity")
    ev=s.get("evidence");bins=s.get("bins")
    require(isinstance(ev,list) and len(ev)<=100000,"invalid evidence collection")
    require(isinstance(bins,list) and 0<len(bins)<=20000,"missing or oversized bin list")
    by_id={}
    for e in ev:
        require(isinstance(e,dict) and valid_label(e.get("id")) and e["id"] not in by_id,
                "invalid or duplicate evidence ID")
        by_id[e["id"]]=e
    def claim(id_,claim_kind,frame_id=None,payload_id=None,reference_id=None):
        if not isinstance(id_,str):return False
        e=by_id.get(id_)
        if e is None:return False
        source=e.get("source")
        source_ok=(source=="model_truth" if kind=="synthetic" else
            source=="independent_measurement" or
              (source=="manufacturer_contract" and claim_kind=="optical_exposure_mapping"))
        if not (e.get("kind")==claim_kind and source_ok and e.get("source_kind")==kind and
                e.get("scope")==sc and valid_label(e.get("source_evidence")) and
                e.get("segment_id")==s["segment_id"] and e.get("acquisition_id")==s["acquisition_id"] and
                e.get("epoch_id")==s["epoch_id"]):
            return False
        # A generic optical contract may describe a scope, but each
        # frame role, payload link and independent displacement needs exact identity.
        if frame_id is not None and e.get("frame_id")!=frame_id:return False
        if payload_id is not None and e.get("payload_id")!=payload_id:return False
        if reference_id is not None and e.get("reference_id")!=reference_id:return False
        return True

    reasons=Counter()
    if not claim(s.get("context_evidence"),"context"):
        reasons["missing exact mode/context coverage evidence"]+=1
    if not claim(s.get("marker_evidence"),"optical_exposure_mapping"):
        reasons["missing exact optical marker/exposure mapping evidence"]+=1

    prior_index=None;frame_seen={};data_seen=set();ref_seen=set()
    frame_ref_count=Counter();roles=Counter();association=Counter()
    optical_n=[];data_n=[];local_candidates=[]
    for b in bins:
        require(isinstance(b,dict),"invalid bin")
        i=b.get("index")
        require(type(i) is int and 0<=i<=10**9,"invalid bin index")
        if prior_index is not None:
            require(i>prior_index,"duplicated or out-of-order bin")
            if i!=prior_index+1:reasons["gap in observation indices"]+=1
        prior_index=i
        if b.get("observed_same_scope") is not True:
            reasons["mixed or unknown mode/surface/epoch in bin"]+=1
        if b.get("complete") is not True:
            reasons["incomplete observation"]+=1
        optical=b.get("optical");data=b.get("data")
        require(isinstance(optical,list) and isinstance(data,list) and len(optical)<=32 and len(data)<=32,
                "invalid or oversized optical/USB observation list")
        optical_n.append(len(optical));data_n.append(len(data))
        for f in optical:
            require(isinstance(f,dict) and valid_label(f.get("id")) and f["id"] not in frame_seen,
                    "duplicate or missing optical marker identity")
            require(f.get("role") in ROLES,"unknown frame role label")
            fid=f["id"]
            # Role declaration must be independently bound to THIS frame.
            # A general contract by itself is not a per-frame classifier.
            role=f["role"] if claim(f.get("role_evidence"),"frame_role",frame_id=fid) else "unknown"
            roles[role]+=1
            frame_seen[fid]=(i,role)
        bin_candidate=False;candidate_frame=None
        for payload in data:
            require(isinstance(payload,dict) and valid_label(payload.get("id")) and payload["id"] not in data_seen,
                    "duplicate or missing USB data identity")
            pid=payload["id"];data_seen.add(pid)
            fids=payload.get("frame_ids")
            require(isinstance(fids,list) and len(fids)<=32 and all(valid_label(x) for x in fids) and
                    len(set(fids))==len(fids),"invalid/duplicate frame membership declaration")
            delta=payload.get("delta_counts")
            require(vector(delta,True),"invalid actual USB displacement vector")
            assoc_ok=(len(fids)==1 and claim(payload.get("association_evidence"),"frame_to_payload",
                                             frame_id=fids[0],payload_id=pid))
            if not assoc_ok:
                association["unresolved_or_non_one_to_one"]+=1;continue
            fid=fids[0]
            if fid not in frame_seen:
                association["unobserved_or_future_frame"]+=1;continue
            frame_ref_count[fid]+=1
            previous_ref=frame_ref_count[fid]>1
            if previous_ref:
                association["reused_frame_reference"]+=1;continue
            fi,role=frame_seen[fid]
            if role!="tracking":
                association["nontracking_or_unknown_role"]+=1;continue
            if fi!=i:
                association["cross_bin_frame"]+=1;continue
            ref=payload.get("reference")
            if not isinstance(ref,dict):
                association["missing_independent_displacement"]+=1;continue
            rid=ref.get("id");expect=ref.get("delta_counts");u=ref.get("uncertainty_counts")
            ref_ok=(valid_label(rid) and rid not in ref_seen and vector(expect) and safe_num(u,0,1e6) and
                    ref.get("frame_id")==fid and valid_label(ref.get("count_scale_evidence")) and
                    valid_label(ref.get("timebase_evidence")) and claim(ref.get("evidence"),"independent_displacement",
                         frame_id=fid,payload_id=pid,reference_id=rid))
            if not ref_ok:
                association["missing_or_reused_independent_displacement"]+=1;continue
            ref_seen.add(rid)
            if max(abs(x) for x in expect)<=u:
                association["reference_displacement_not_resolved"]+=1;continue
            if max(abs(x-y) for x,y in zip(delta,expect))>u or delta==[0,0]:
                association["payload_inconsistent_with_independent_displacement"]+=1;continue
            association["independent_payload_candidate"]+=1
            if len(optical)==len(data)==1 and b.get("complete") is True and b.get("observed_same_scope") is True:
                bin_candidate=True;candidate_frame=fid
        if bin_candidate:local_candidates.append(candidate_frame)

    w=s.get("w121_segment")
    raw_light=hist(optical_n);raw_data=hist(data_n)
    w_ok=(isinstance(w,dict) and sha_label(w.get("report_sha256")) and
          w.get("segment_id")==s["segment_id"] and w.get("capture_kind")==kind and
          w.get("marker_definition")==sc["marker_definition"] and w.get("usb_endpoint")==sc["usb_endpoint"] and
          type(w.get("scored")) is int and w["scored"]==len(bins) and
          hist_valid(w.get("optical_hist")) and hist_valid(w.get("data_hist")) and
          w["optical_hist"]==raw_light and w["data_hist"]==raw_data and
          w.get("continuous") is True and w.get("phase_metrics_allowed") is True and
          w.get("target_usb_packets_verified") is True and
          w.get("gap_free_unambiguous") is True)
    if not w_ok:reasons["W121 source summary/scope/coverage not bound to presented bins"]+=1
    if raw_light!={"1":len(bins)}:reasons["not one optical marker per scored bin"]+=1
    if raw_data!={"1":len(bins)}:reasons["not one USB observation per scored bin"]+=1
    if roles["nontracking"] or roles["unknown"]:
        reasons["nontracking or unknown-role optical markers"]+=roles["nontracking"]+roles["unknown"]
    # Repeated frame references invalidate earlier local candidate as well.
    unique_candidates=sum(frame_ref_count[f]==1 for f in local_candidates)
    if unique_candidates!=len(bins):reasons["not one independently evidenced fresh tracking payload per scored bin"]+=len(bins)-unique_candidates
    acceptable=not reasons
    if acceptable:
        status=("MODEL_ONLY_SCOPE_CANDIDATE" if kind=="synthetic" else
                "REFERENCE_BOARD_SCOPE_CANDIDATE" if kind=="reference_board" else
                "SELF_REPORTED_SCOPE_CANDIDATE_NOT_HARDWARE_VERIFIED")
    else:status="BLOCKED_OR_NOT_ONE_TO_ONE_IN_SUPPLIED_SCOPE"
    return {"segment_id":s["segment_id"],"acquisition_id":s["acquisition_id"],"epoch_id":s["epoch_id"],
        "raw_trace_sha256":s["raw_trace_sha256"],"source_kind":kind,"scope":sc,"scope_sha256":digest(sc),
        "scored_bins":len(bins),"observed_optical_count_histogram":raw_light,"observed_usb_data_count_histogram":raw_data,
        "observed_roles_with_declared_scoped_evidence":dict(roles),
        "observed_payload_association_results":dict(association),
        "unique_same_bin_displacement_candidates":unique_candidates,
        "W121_aggregate_matches":w_ok,"blocking_reasons":dict(reasons),"status":status,
        "scope_candidate_only":acceptable,"hardware_verified":False,"SensorLock_verified":False,
        "frame_sync_verified":False,"physical_latency_measured":False,"actuator_allowed":False}

def audit(data):
    require(isinstance(data,dict) and data.get("format")==FORMAT,"unknown audit format")
    segments=data.get("segments");requested=data.get("required_scopes")
    require(isinstance(segments,list) and 0<len(segments)<=32,"segment collection missing or oversized")
    require(isinstance(requested,list) and len(requested)<=64 and all(scope_valid(s) for s in requested),
            "required scope list incomplete")
    require(all(isinstance(s,dict) and isinstance(s.get("bins"),list) for s in segments),"invalid segment bins")
    require(sum(len(s["bins"]) for s in segments)<=20000,"dataset exceeds total 20000 bin cap")
    ids=set();out=[]
    for s in segments:
        r=audit_segment(s)
        key=r["acquisition_id"],r["segment_id"],r["epoch_id"]
        require(key not in ids,"duplicate segment identity");ids.add(key);out.append(r)
    req=[digest(s) for s in requested]
    require(len(set(req))==len(req),"duplicate requested scope")
    coverage=[]
    for sc,fp in zip(requested,req):
        candidates=[r for r in out if r["scope_sha256"]==fp]
        entry={"scope":sc,"scope_sha256":fp}
        # Neither a reference board nor synthetic fixture fulfills a real scope.
        for kind in KINDS:
            same=[r for r in candidates if r["source_kind"]==kind]
            qualifying=[r for r in same if r["scope_candidate_only"]]
            entry[kind]={"segments":len(same),"declared_candidate_segments":len(qualifying),
                "distinct_declared_acquisitions":len({r["acquisition_id"] for r in qualifying}),
                "distinct_raw_trace_identities":len({r["raw_trace_sha256"] for r in qualifying})}
        coverage.append(entry)
    return {"input_metadata_self_reported_not_authenticated":True,
        "segments":out,"requested_scope_coverage_separated_by_source":coverage,
        "note":"Only within each exact declared scope; no evidence for unobserved conditions. Missing/ambiguous roles or payload links are unresolved, not sensor faults.",
        "hardware_verified":False,"SensorLock_verified":False,"frame_sync_verified":False,
        "physical_latency_measured":False,"actuator_allowed":False}

def baseline():
    evidence={}
    for name,expected in BASELINE_PINS.items():
        raw=(RESEARCH/name).read_bytes();require(hashlib.sha256(raw).hexdigest()==expected,"prior evidence changed")
        evidence[name]=parse(raw)
    w=evidence["W121-LAB/example_report.json"];p=evidence["W142-LAB/baseline-evidence.json"]
    return {"W121_preserved_example":{"capture_kind":w["capture_kind"],
                "optical_phase_criteria_met":w["optical_phase_criteria_met"],
                "exposure_phase_candidate_only":w["exposure_phase_candidate_only"],
                "frame_to_USB_payload_latency_not_calculated":w["frame_to_USB_payload_latency_not_calculated"]},
            "W142_preserved_actual_period_observations":p["physical_period_observations_ORCUS"],
            "frame_role_and_independent_displacement_records_present":False,
            "patent_context":"US12498798B2 claim 1: another optical-navigation design can capture shutter-tuning frames during a mode transition that are not used for displacement. This does not identify the PAW NEXT I implementation.",
            "actual_ORCUS_frame_role_observations":0,
            "hardware_verified":False,"SensorLock_verified":False,"frame_sync_verified":False,
            "physical_latency_measured":False,"actuator_allowed":False}

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset",type=Path,help="explicit offline evidence JSON; no source paths followed")
    args=parser.parse_args(argv)
    try:
        out=baseline()
        if args.dataset:
            require(args.dataset.stat().st_size<=32*1024*1024,"input exceeds 32 MB cap")
            out["dataset"]=audit(parse(args.dataset.read_bytes()))
        print(json.dumps(out,indent=2,allow_nan=False))
        return 0
    except (OSError,ValueError,TypeError,KeyError,RecursionError) as e:
        print(json.dumps({"error":str(e),"hardware_verified":False,"SensorLock_verified":False,"actuator_allowed":False}),file=sys.stderr)
        return 1

if __name__=="__main__":sys.exit(main())
