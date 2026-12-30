"""Strictly synthetic fixture builders for W143."""
import copy
import hashlib
import audit as a

def hid(v):return hashlib.sha256(v.encode()).hexdigest()

def scope(**changes):
    sc={"device_instance":"SYNTHETIC MODEL ONLY","firmware_sha256":hid("fixture image"),
         "mode":"fixture-steady","mode_state":"stable","previous_mode":None,
         "surface":"fixture-surface","motion_condition":"fixture-motion",
         "link":"wired","polling_hz":8000,"marker_definition":"pulse_centroid",
         "usb_endpoint":"synthetic ep","settings_fingerprint":"fixture-context"}
    sc.update(changes);return sc

def segment(n=12,mode="tracking_only",sid="a",sc=None,old_summary=None,report_hash=None):
    sc=scope() if sc is None else sc
    capture="synthetic-acq-"+sid;ep="fixture-epoch-"+sid
    seg={"source_kind":"synthetic","segment_id":sid,"acquisition_id":capture,"epoch_id":ep,
         "raw_trace_sha256":hid("fixture trace "+sid),"scope":sc,"context_evidence":"context",
         "marker_evidence":"optical","evidence":[],"bins":[]}
    def claim(id_,kind,**extra):
        seg["evidence"].append({"id":id_,"kind":kind,"source":"model_truth","source_kind":"synthetic",
            "scope":copy.deepcopy(sc),"source_evidence":"synthetic hidden-role truth only",
            "segment_id":sid,"acquisition_id":capture,"epoch_id":ep,**extra})
        return id_
    claim("context","context")
    claim("optical","optical_exposure_mapping")
    for i in range(n):
        f="frame-"+str(i);p="payload-"+str(i);r="ref-"+str(i)
        is_nontracking=mode=="mixed_roles" and i%4==3
        role="nontracking" if is_nontracking else "tracking"
        role_evidence=claim("role-"+str(i),"frame_role",frame_id=f)
        used_f="frame-"+str(i-1) if is_nontracking else f
        assoc=claim("association-"+str(i),"frame_to_payload",frame_id=used_f,payload_id=p)
        # Independent displacement fixture for tracking frame. For a tuning
        # bin, model an old-frame report with no new independent reference.
        ref=None
        if not is_nontracking:
            ref={"id":r,"frame_id":f,"delta_counts":[4,-3],"uncertainty_counts":0.1,
                 "count_scale_evidence":"synthetic scale only","timebase_evidence":"synthetic common timebase only",
                 "evidence":claim("reference-"+str(i),"independent_displacement",
                                  frame_id=f,payload_id=p,reference_id=r)}
        seg["bins"].append({"index":i,"complete":True,"observed_same_scope":True,
            "optical":[{"id":f,"role":role,"role_evidence":role_evidence}],
            "data":[{"id":p,"delta_counts":[4,-3],"frame_ids":[used_f],
                     "association_evidence":assoc,"reference":ref}]})
    if old_summary is None:
        old_summary={"id":sid,"continuous":True,
                     "bin_counts":{"scored":n,"histogram":{"1":n},"excluded_USB_intervals":0,
                                   "excluded_record_boundaries":0,"ambiguous_boundary_bins":0},
                     "target_USB_packet_bin_histogram":{"usb_data":{"1":n}}}
    b=old_summary["bin_counts"]
    seg["w121_segment"]={"segment_id":old_summary["id"],"report_sha256":report_hash or hid("fixture W121 summary"),
        "capture_kind":"synthetic","marker_definition":sc["marker_definition"],"usb_endpoint":sc["usb_endpoint"],
        "scored":b["scored"],"optical_hist":b["histogram"],
        "data_hist":old_summary["target_USB_packet_bin_histogram"]["usb_data"],
        "continuous":old_summary["continuous"],"phase_metrics_allowed":True,"target_usb_packets_verified":True,
        "gap_free_unambiguous":not any(b[x] for x in ("excluded_USB_intervals","excluded_record_boundaries","ambiguous_boundary_bins"))}
    return seg

def dataset(segments,requested=None):
    return {"format":a.FORMAT,"required_scopes":requested if requested is not None else [segments[0]["scope"]],
            "segments":segments}
