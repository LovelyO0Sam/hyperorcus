#!/usr/bin/env python3
"""Host-only normalized timing ledger audit. No USB/device access or actuation."""
import csv
import json
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D, InvalidOperation
from pathlib import Path
from statistics import median

PERIOD = D("125")
MARGINS = (22, 16, 12, 10)
MIN_SAMPLES = 24000
MAX_ROWS = 120000
MAX_BYTES = 16 * 1024 * 1024
FIELDS = {"time_us", "event", "endpoint", "token_id", "report_id",
          "expected_token_id", "clock_id"}
SEMANTICS = {"sof": "sof_start", "host_in": "bus_in_start",
             "ready": "report_ready", "data_ack": "bus_ack_end"}
EVENTS = set(SEMANTICS) | {"gap"}

class AuditError(ValueError):
    pass

def number(value, name, upper):
    # Capture-relative microseconds; bound length and decimal exponent.
    s = str(value)
    if len(s) > 32:
        raise AuditError(name)
    try:
        q = D(s)
        if not q.is_finite() or q < 0 or q > upper or q.as_tuple().exponent < -9:
            raise AuditError(name)
        return q
    except InvalidOperation as ex:
        raise AuditError(name) from ex

def label(v, name):
    if not isinstance(v, str) or not v.strip() or v != v.strip() or len(v) > 128:
        raise AuditError(name)
    return v

def metadata(m):
    if not isinstance(m, dict) or type(m.get("schema_version")) is not int or m.get("schema_version") != 1:
        raise AuditError("metadata schema_version=1 required")
    if m.get("clock_basis") != "common_monotonic_capture_relative":
        raise AuditError("one common capture-relative clock required")
    if m.get("time_unit") != "us" or m.get("timestamp_semantics") != SEMANTICS:
        raise AuditError("timestamp origin/units/semantics mismatch")
    if m.get("all_motion_in_observed") is not True:
        raise AuditError("complete IN observation declaration required")
    if m.get("trace_kind") not in ("synthetic", "declared_decoded_bus"):
        raise AuditError("trace_kind: synthetic or declared_decoded_bus")
    if not isinstance(m.get("trial_margin_us"), int) or m["trial_margin_us"] not in MARGINS:
        raise AuditError("trial_margin_us must be 22,16,12 or 10")
    label(m.get("port"), "port"); label(m.get("clock_id"), "clock_id")
    if "timestamp_uncertainty_us" not in m:
        raise AuditError("absolute per-event uncertainty bound required (including sync/rounding)")
    return number(m["timestamp_uncertainty_us"], "timestamp_uncertainty_us", D(10))

def audit(rows, m):
    u = metadata(m)
    pair_error = 2*u
    margin = D(m["trial_margin_us"])
    sof = []
    tokens = {}
    ordered = []
    ready = {}
    acks = {}
    target_count = Counter()
    ack_count = Counter()
    by_epoch = defaultdict(list)
    faults = Counter()
    slips = Counter()
    last = None
    for i, row in enumerate(rows, 1):
        if i > MAX_ROWS:
            raise AuditError("row limit exceeded")
        if not FIELDS <= row.keys() or None in row or any(row.get(k) is None for k in FIELDS):
            raise AuditError("missing/extra malformed CSV values at row %d" % i)
        t = number(row["time_us"], "time_us at row %d" % i, D(10000000))
        if last is not None and t < last:
            raise AuditError("clock disorder at row %d" % i)
        last = t
        k = row["event"]
        if k not in EVENTS:
            raise AuditError("unknown event at row %d: expected decoded bus events" % i)
        if row["clock_id"] != m["clock_id"]:
            faults["clock_id_mismatch"] += 1
        if k == "sof":
            if sof and abs(t-sof[-1]-PERIOD)+pair_error > 1:
                faults["irregular_or_uncertain_sof"] += 1
            sof.append(t)
        if row.get("sof_index", "") != "":
            # Optional annotation is chronological SOF index, not target token epoch.
            if row["sof_index"] != str(len(sof)-1):
                faults["wrong_sof_index"] += 1
        if k == "gap":
            faults["capture_gap"] += 1
        if k in ("sof", "gap"):
            if row["endpoint"] or any(row[n] for n in ("token_id", "report_id", "expected_token_id")):
                faults["unexpected_identity_on_boundary"] += 1
            continue
        if row["endpoint"] != "motion":
            raise AuditError("only motion endpoint rows may appear in normalized input")
        if k == "host_in":
            tid = label(row["token_id"], "token_id")
            if row["report_id"] or row["expected_token_id"]:
                faults["unexpected_identity_on_host_in"] += 1
            epoch = len(sof)-1
            by_epoch[epoch].append(tid)
            if tid in tokens:
                faults["duplicate_token_id"] += 1
            else:
                tokens[tid] = (t, epoch)
                ordered.append(tid)
            if epoch < 0:
                faults["token_before_first_sof"] += 1
        elif k == "ready":
            rid = label(row["report_id"], "report_id")
            target = label(row["expected_token_id"], "expected_token_id")
            if row["token_id"]:
                faults["unexpected_actual_identity_on_ready"] += 1
            target_count[target] += 1
            if rid in ready:
                faults["duplicate_ready_id"] += 1
            else:
                ready[rid] = (t, target)
        elif k == "data_ack":
            rid = label(row["report_id"], "report_id")
            tid = label(row["token_id"], "token_id")
            if row["expected_token_id"]:
                faults["unexpected_expected_identity_on_ack"] += 1
            ack_count[tid] += 1
            if rid in acks:
                faults["duplicate_ack_report_id"] += 1
            else:
                acks[rid] = (t, tid)

    if len(sof) < 2:
        faults["no_closed_sof_epoch"] += 1
    for e in range(max(0,len(sof)-1)):
        if len(by_epoch[e]) != 1:
            faults["missing_or_multiple_motion_in"] += 1
    final_epoch = len(sof)-1
    guard = by_epoch[final_epoch]
    if final_epoch < 1 or len(guard) != 1 or not ordered or ordered[-1] != guard[0]:
        faults["missing_or_ambiguous_final_guard_in"] += 1
        guard_id = None
    else:
        guard_id = guard[0]
    for tid,(t,ep) in tokens.items():
        if ep >= 0:
            hi = sof[ep+1] if ep+1 < len(sof) else sof[ep]+PERIOD
            if t-sof[ep] <= pair_error or hi-t <= pair_error:
                faults["token_sof_boundary_ambiguous"] += 1

    scored = {tid for tid,(t,ep) in tokens.items() if 0<=ep<final_epoch}
    after = {a:b for a,b in zip(ordered,ordered[1:])}
    used = set()
    phases = [tokens[tid][0]-sof[tokens[tid][1]] for tid in ordered if tid in scored]
    p = median(phases) if phases else None
    # No wrapped phase aliasing across the SOF boundary; conservatively include
    # the phase error of the sample and the median estimate.
    spread = max((abs(x-p) for x in phases),default=D(0))+2*pair_error if phases else None
    lead = []
    ordered_ok = 0
    for rid,(rt,target) in ready.items():
        if target not in scored:
            faults["target_outside_scored_epochs"] += 1
            continue
        used.add(target)
        tt, ep = tokens[target]
        this_lead = tt-rt
        lead.append(this_lead)
        ok = True
        if target_count[target] != 1:
            faults["target_collision"] += 1
            ok = False
        if this_lead <= pair_error:
            slips["ready_deadline_late_or_uncertain"] += 1
            ok = False
        if target not in after:
            faults["no_observed_next_in_for_report"] += 1
            ok = False
        if rid not in acks:
            slips["missing_ack"] += 1
            continue
        at,act = acks[rid]
        if act != target:
            slips["wrong_token"] += 1
            ok = False
        if ack_count[act] != 1:
            faults["ack_token_collision"] += 1
            ok = False
        if act not in scored:
            faults["ack_outside_scored_epochs"] += 1
            continue
        actual,ae = tokens[act]
        if at-actual <= pair_error or at-rt <= pair_error:
            faults["ack_before_or_ambiguous_after_in_ready"] += 1
            ok = False
        if act not in after:
            ok = False
            if act != target:
                faults["no_observed_next_in_for_ack"] += 1
        else:
            nt = tokens[after[act]][0]
            if nt-at <= pair_error:
                faults["ack_crosses_or_ambiguous_at_next_actual_in"] += 1
                ok = False
        ordered_ok += int(ok)
    for rid in acks:
        if rid not in ready:
            faults["ack_without_ready"] += 1
    if scored-used:
        faults["uncovered_motion_in"] += len(scored-used)
    n = len(lead)
    if ordered_ok < MIN_SAMPLES:
        faults["insufficient_strict_order_reports"] += 1
    medlead = median(lead) if lead else None
    minlead = min(lead) if lead else None
    if spread is None or spread > 2:
        faults["unstable_or_uncertain_in_phase"] += 1
    if not lead or abs(medlead-margin)+pair_error > 2 or minlead-pair_error < margin-3 or minlead-pair_error <= 0:
        faults["lead_margin_not_certified"] += 1
    def val(x):
        return float(x) if x is not None else None
    return dict(
        schema_version=1, passed=not faults and not slips and ordered_ok==n,
        result_meaning="input_consistency_under_declared_bounds_only",
        trace_kind_declared=m["trace_kind"], input_provenance_verified=False,
        physical_verified=False, sensorlock_verified=False,
        hardware_latency_verified=False, port=m["port"], clock_id=m["clock_id"],
        margin_us=int(margin), event_timestamp_uncertainty_us=val(u),
        relative_time_uncertainty_us=val(pair_error),
        candidate_report_count=n, strict_order_report_count=ordered_ok,
        final_guard_observed=guard_id is not None, final_guard_scored=False,
        closed_sof_epochs=max(0, len(sof)-1),
        observed_sof_span_us=val(sof[-1]-sof[0]) if len(sof)>=2 else None,
        median_in_phase_us=val(p), worst_case_phase_deviation_us=val(spread),
        median_report_lead_us=val(medlead),
        conservative_min_report_lead_us=val(minlead-pair_error) if lead else None,
        faults=dict(faults), slips=dict(slips))

def load_metadata(path):
    raw=Path(path)
    if raw.stat().st_size>32768:
        raise AuditError("metadata too large")
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d:
                raise AuditError("duplicate metadata key")
            d[k]=v
        return d
    return json.loads(raw.read_text(encoding="utf-8-sig"),object_pairs_hook=unique)

def main(argv=None):
    a=sys.argv[1:] if argv is None else argv
    if len(a)!=2:
        print("usage: python -B audit.py TRACE.csv METADATA.json",file=sys.stderr)
        return 2
    try:
        m=load_metadata(a[1])
        path=Path(a[0])
        if path.stat().st_size>MAX_BYTES:
            raise AuditError("CSV too large")
        with path.open(encoding="utf-8-sig",newline="") as f:
            r=csv.DictReader(f)
            if not r.fieldnames or len(r.fieldnames)!=len(set(r.fieldnames)) or not FIELDS <= set(r.fieldnames) or set(r.fieldnames)-FIELDS-{"sof_index"}:
                raise AuditError("invalid or duplicate CSV columns")
            out=audit(r,m)
        print(json.dumps(out,indent=2,allow_nan=False))
        return 0 if out["passed"] else 1
    except (AuditError,ValueError,OSError,csv.Error,KeyError,TypeError) as e:
        print(json.dumps({"passed":False,"input_error":str(e),"physical_verified":False,
                          "sensorlock_verified":False},ensure_ascii=False),file=sys.stderr)
        return 2
if __name__=="__main__":
    raise SystemExit(main())
