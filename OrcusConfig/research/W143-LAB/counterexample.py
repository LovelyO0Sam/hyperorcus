"""Use the unchanged W121 analyzer on two deliberately indistinguishable models."""
import hashlib
import json
from pathlib import Path
import sys
from collections import Counter
import audit as a
from fixture import segment,scope,dataset

W121=a.RESEARCH/"W121-LAB"
PINS={"analyze.py":"4ead037d90b6f9c8e093e99c1c6bbf3d39cd7ad10f1e3eb0cd3b4a3f75a80cba",
      "test_analysis.py":"b6fb7f98bdd4af04aa412b85a211176fa1c38cae9057998369297141b6b54988"}

def main():
    for n,h in PINS.items():
        if hashlib.sha256((W121/n).read_bytes()).hexdigest()!=h:raise ValueError("W121 source changed")
    sys.path.insert(0,str(W121))
    import test_analysis as old  # known offline fixture and analyzer only
    meta,rows=old.big()
    visible_id=a.digest([meta,rows])
    report_a=old.evaluate(meta,rows)
    # The hidden frame roles and payload membership are deliberately absent
    # from W121's event inputs. Both worlds use these same observable events.
    report_b=old.evaluate(meta,rows)
    if report_a!=report_b:raise RuntimeError("expected identical observable report")
    if not report_a["optical_phase_criteria_met"]:raise RuntimeError("fixture not optically stable")
    if report_a["exposure_phase_candidate_only"] or report_a["SensorLock_verified"]:
        raise RuntimeError("synthetic classification unexpectedly promoted")
    sc=scope(mode="fixture-target",mode_state="transition",previous_mode="fixture-prior")
    counts={}
    report_hash=a.digest(report_a)
    for hidden in ("tracking_only","mixed_roles"):
        total_role=Counter();total_assoc=Counter();candidate=0;status=[]
        for old_s in report_a["segments"]:
            n=old_s["bin_counts"]["scored"]
            one=segment(n=n,mode=hidden,sid=old_s["id"],sc=sc,old_summary=old_s,report_hash=report_hash)
            result=a.audit(dataset([one]))["segments"][0]
            if not result["W121_aggregate_matches"]:raise RuntimeError("fixture summary not bound")
            total_role.update(result["observed_roles_with_declared_scoped_evidence"])
            total_assoc.update(result["observed_payload_association_results"])
            candidate+=result["unique_same_bin_displacement_candidates"]
            status.append(result["status"])
        counts[hidden]={"model_roles":dict(total_role),"model_payload_links":dict(total_assoc),
                        "unique_same_bin_candidates":candidate,"scope_statuses":status}
    visible=report_a["active_summary"]
    n=visible["scored_microframes"]
    if n!=10080 or visible["pooled_optical_count_histogram"]!={"1":n}:raise RuntimeError("unexpected W121 fixture count")
    if counts["tracking_only"]["unique_same_bin_candidates"]!=n or counts["mixed_roles"]["unique_same_bin_candidates"]>=n:
        raise RuntimeError("counterexample did not distinguish model role evidence")
    out={"evidence_kind":"synthetic_models_only, never ORCUS sensor data",
        "pinned_W121_source":PINS,
        "identical_visible_event_digest":visible_id,"unchanged_W121_reports_identical":True,
        "unchanged_W121_optical_criteria_met":report_a["optical_phase_criteria_met"],
        "unchanged_W121_exposure_candidate":report_a["exposure_phase_candidate_only"],
        "W121_scored_microframes":n,"W121_optical_histogram":visible["pooled_optical_count_histogram"],
        "W121_USB_data_histogram_by_segment":[s["target_USB_packet_bin_histogram"]["usb_data"] for s in report_a["segments"]],
        "W121_circular_phase":visible["circular_phase"],
        "W143_hidden_world_results":counts,
        "note":"The periodic nontracking pattern and repeated payload links are invented adversarial statistical fixtures, not descriptions or measurements of any PixArt/ORCUS mechanism. W121 appropriately cannot see frame role or USB payload identity; it does not claim it can.",
        "hardware_verified":False,"SensorLock_verified":False,"frame_sync_verified":False,
        "physical_latency_measured":False,"actuator_allowed":False}
    print(json.dumps(out,indent=2))
if __name__=="__main__":main()
