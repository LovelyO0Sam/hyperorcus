import copy,unittest
import audit as a
from fixture import dataset,scope,segment

def check(s):return a.audit(dataset([s]))["segments"][0]

class ScopeTests(unittest.TestCase):
    def test_model_candidate_never_hardware(self):
        r=check(segment())
        self.assertEqual(r["status"],"MODEL_ONLY_SCOPE_CANDIDATE")
        self.assertEqual(r["unique_same_bin_displacement_candidates"],12)
        self.assertTrue(r["W121_aggregate_matches"])
        for k in ("hardware_verified","SensorLock_verified","frame_sync_verified","physical_latency_measured","actuator_allowed"):
            self.assertFalse(r[k])
    def test_scope_exact(self):
        for field,value in [
                ("device_instance","other board"),("firmware_sha256","f"*64),("mode","different mode"),
                ("surface","other surface"),("link","wireless"),("polling_hz",1000),
                ("marker_definition","leading_edge"),("usb_endpoint","other endpoint"),
                ("settings_fingerprint","different settings"),("motion_condition","other motion")]:
            s=segment();s["scope"][field]=value
            with self.subTest(field=field):
                r=check(s);self.assertFalse(r["scope_candidate_only"])
                self.assertEqual(r["unique_same_bin_displacement_candidates"],0)
    def test_context_missing(self):
        s=segment();s["context_evidence"]=None
        r=check(s);self.assertFalse(r["scope_candidate_only"])
        self.assertIn("missing exact mode/context coverage evidence",r["blocking_reasons"])
    def test_transition_claim_does_not_cross_mode(self):
        s=segment();s["scope"].update(mode="target mode",mode_state="transition",previous_mode="fixture-steady")
        r=check(s);self.assertFalse(r["scope_candidate_only"])
    def test_explicit_transition_separate_scope(self):
        old_sc=scope()
        trans=scope(mode="other model mode",mode_state="transition",previous_mode="fixture-steady")
        s=segment(sc=trans)
        out=a.audit(dataset([s],requested=[old_sc,trans]))
        coverage=out["requested_scope_coverage_separated_by_source"]
        self.assertEqual(coverage[0]["synthetic"]["declared_candidate_segments"],0)
        self.assertEqual(coverage[1]["synthetic"]["declared_candidate_segments"],1)
        self.assertEqual(coverage[1]["orcus_external"]["declared_candidate_segments"],0)
    def test_unknown_mixed_mode_rejected(self):
        s=segment();s["scope"]["mode"]="mixed"
        with self.assertRaisesRegex(ValueError,"scope"):check(s)
    def test_epoch_acquisition_and_segment_binding(self):
        for field in ("epoch_id","acquisition_id","segment_id"):
            s=segment();s["evidence"][2][field]="old evidence window"
            with self.subTest(field=field):
                r=check(s);self.assertFalse(r["scope_candidate_only"])
                self.assertEqual(r["observed_roles_with_declared_scoped_evidence"].get("unknown"),1)

class ObservationTests(unittest.TestCase):
    def test_tuning_role_does_not_equal_tracking(self):
        good=check(segment());bad=check(segment(mode="mixed_roles"))
        self.assertEqual(good["observed_optical_count_histogram"],bad["observed_optical_count_histogram"])
        self.assertEqual(good["observed_usb_data_count_histogram"],bad["observed_usb_data_count_histogram"])
        self.assertEqual(bad["observed_roles_with_declared_scoped_evidence"],{"tracking":9,"nontracking":3})
        self.assertEqual(bad["observed_payload_association_results"]["reused_frame_reference"],3)
        self.assertEqual(bad["unique_same_bin_displacement_candidates"],6)
        self.assertFalse(bad["scope_candidate_only"])
    def test_marker_without_role_evidence(self):
        s=segment();s["bins"][1]["optical"][0]["role_evidence"]=None
        r=check(s);self.assertFalse(r["scope_candidate_only"])
        self.assertEqual(r["observed_roles_with_declared_scoped_evidence"]["unknown"],1)
    def test_missing_marker_mapping(self):
        s=segment();s["marker_evidence"]=None
        r=check(s);self.assertFalse(r["scope_candidate_only"])
        self.assertIn("missing exact optical marker",str(r["blocking_reasons"]))
    def test_missing_or_mixed_observations(self):
        for name in ("complete","observed_same_scope"):
            s=segment();s["bins"][4][name]=False
            with self.subTest(name=name):
                r=check(s);self.assertFalse(r["scope_candidate_only"])
        s=segment();s["bins"].pop(4)
        r=check(s);self.assertFalse(r["scope_candidate_only"])
        self.assertIn("gap in observation indices",r["blocking_reasons"])
    def test_unqualified_w121_source(self):
        for key,val in [("target_usb_packets_verified",False),("phase_metrics_allowed",False),("gap_free_unambiguous",False),
                        ("continuous",False),("marker_definition","leading_edge"),("scored",11),
                        ("data_hist",{"1":11,"0":1}),("segment_id","other segment")]:
            s=segment();s["w121_segment"][key]=val
            with self.subTest(key=key):
                r=check(s);self.assertFalse(r["scope_candidate_only"])
                self.assertFalse(r["W121_aggregate_matches"])
    def test_offscreen_missing_usb_data(self):
        s=segment();s["bins"][4]["data"]=[]
        r=check(s);self.assertFalse(r["scope_candidate_only"])
        self.assertEqual(r["observed_usb_data_count_histogram"],{"0":1,"1":11})
    def test_no_independent_displacement(self):
        s=segment();s["bins"][4]["data"][0]["reference"]=None
        r=check(s);self.assertFalse(r["scope_candidate_only"])
        self.assertEqual(r["observed_payload_association_results"]["missing_independent_displacement"],1)
    def test_usb_truth_not_independent(self):
        s=segment();e=next(x for x in s["evidence"] if x["kind"]=="independent_displacement")
        e["source"]="usb_payload"
        r=check(s);self.assertFalse(r["scope_candidate_only"])
    def test_missing_count_scale_or_common_timebase_evidence(self):
        for key in ("count_scale_evidence","timebase_evidence"):
            s=segment();s["bins"][1]["data"][0]["reference"][key]=""
            with self.subTest(key=key):
                r=check(s);self.assertFalse(r["scope_candidate_only"])
                self.assertEqual(r["observed_payload_association_results"]["missing_or_reused_independent_displacement"],1)
    def test_timing_nearest_not_independent_association(self):
        s=segment();e=next(x for x in s["evidence"] if x["kind"]=="frame_to_payload");e["source"]="nearest_timestamp"
        r=check(s);self.assertFalse(r["scope_candidate_only"])
    def test_payload_wrong_displacement(self):
        s=segment();s["bins"][1]["data"][0]["delta_counts"]=[4,2]
        r=check(s);self.assertEqual(r["observed_payload_association_results"]["payload_inconsistent_with_independent_displacement"],1)
        self.assertFalse(r["scope_candidate_only"])
    def test_zero_or_uncertain_reference(self):
        s=segment();s["bins"][1]["data"][0]["reference"]["uncertainty_counts"]=10
        r=check(s);self.assertFalse(r["scope_candidate_only"])
        self.assertEqual(r["observed_payload_association_results"]["reference_displacement_not_resolved"],1)
    def test_repeated_displacement_reference_rejected(self):
        s=segment();r0=s["bins"][0]["data"][0]["reference"]["id"]
        p=s["bins"][1]["data"][0];p["reference"]["id"]=r0
        next(x for x in s["evidence"] if x["id"]==p["reference"]["evidence"])["reference_id"]=r0
        r=check(s);self.assertFalse(r["scope_candidate_only"])
    def test_future_frame_reference(self):
        s=segment();p=s["bins"][0]["data"][0];p["frame_ids"]=["frame-2"]
        next(x for x in s["evidence"] if x["id"]==p["association_evidence"])["frame_id"]="frame-2"
        r=check(s);self.assertFalse(r["scope_candidate_only"])
        self.assertEqual(r["observed_payload_association_results"]["unobserved_or_future_frame"],1)
    def test_multiple_membership_not_one_to_one(self):
        s=segment();s["bins"][4]["data"][0]["frame_ids"]=["frame-3","frame-4"]
        r=check(s);self.assertFalse(r["scope_candidate_only"])
    def test_duplicate_frame_or_payload_or_bin(self):
        for kind in ("optical","data"):
            s=segment();s["bins"][1][kind][0]["id"]=s["bins"][0][kind][0]["id"]
            with self.subTest(kind=kind),self.assertRaisesRegex(ValueError,"duplicate"):
                check(s)
        s=segment();s["bins"][1]["index"]=0
        with self.assertRaisesRegex(ValueError,"duplicate"):check(s)
    def test_model_truth_cannot_authorize_other_source(self):
        s=segment()
        s["source_kind"]="orcus_external"  # deliberate negative provenance test; fixture only
        s["w121_segment"]["capture_kind"]="orcus_external"
        for e in s["evidence"]:e["source_kind"]="orcus_external"  # source still model_truth
        r=check(s);self.assertFalse(r["scope_candidate_only"]);self.assertFalse(r["hardware_verified"])
    def test_requested_missing_scopes(self):
        s=segment();new=scope(surface="other surface")
        out=a.audit(dataset([s],[s["scope"],new]))
        self.assertEqual(out["requested_scope_coverage_separated_by_source"][1]["synthetic"]["segments"],0)
    def test_invalid_json_duplicate_nonfinite(self):
        for raw in (b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":Infinity}'):
            with self.assertRaises(ValueError):a.parse(raw)
    def test_baseline_no_actual_role_observation(self):
        r=a.baseline();self.assertEqual(r["actual_ORCUS_frame_role_observations"],0)
        self.assertFalse(r["hardware_verified"])
if __name__=="__main__":unittest.main(verbosity=2)
