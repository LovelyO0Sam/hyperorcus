from __future__ import annotations
from copy import deepcopy
import hashlib
import itertools
import json
import unittest
import audit as a

def hashid(x):
    return hashlib.sha256(x.encode("utf-8")).hexdigest()

def row(i,p,period,split="train",**updates):
    r={"sample_id":f"synthetic-sample-{i}","acquisition_id":f"synthetic-acq-{i}",
       "device_instance":"synthetic-model-only","source_kind":"synthetic",
       "capture_evidence":"Synthetic unit-test fixture; not physical data",
       "firmware_sha256":hashid("synthetic-firmware"),"raw_trace_sha256":hashid(f"trace-{i}"),
       "w121_report_sha256":hashid(f"report-{i}"),"split":split,"p":p,
       "context":{"link":"wired-fixture","polling_hz":8000,"profile":"fixture-config",
                  "surface":"fixture-surface","motion_state":"fixture-active","power_state":"fixture-power",
                  "temperature_band":"fixture-temp","other_settings_fingerprint":"model-constant",
                  "measurement_chain_id":"fixture-chain"},
       "period":{"unit":"us","median_us":period,"min_us":period-0.01,"max_us":period+0.01,
                 "intervals":600,"short_intervals":0,"long_intervals":0,"continuous":True,"role":"active"},
       "calibration":{"source":"optical_pulse","documented":True,"resolution_timewalk_included":True,
          "waveform_and_dark_control":True,"positive_reference_checked":True,
          "optical_clock_id":"fixture-clock","measurement_evidence":"simulation only",
          "marker_definition":"synthetic marker","per_edge_bound_ns":10.0,"clock_scale_bound_ppm":5.0,
          "exposure_mapping":"unverified"}}
    r.update(updates)
    return r

def dataset(rows,predeclared=True):
    return {"format":a.VERSION,"split_declared_before_data":predeclared,
            "analysis_plan_evidence":"fixture plan only","rows":rows}

def testdata(heldout_period=50.0,heldout_p=40):
    return [
        row(0,20,25.0), row(1,20,25.01), row(2,30,37.5), row(3,30,37.49),
        row(4,heldout_p,heldout_period,"heldout"),row(5,heldout_p,heldout_period+0.01,"heldout")
    ]

class NativeEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.native=a.baseline()
    def test_counts(self):
        n=self.native["native"]
        self.assertEqual(n["entries_per_stub"],40)
        self.assertEqual(n["entries_with_one_p"],28)
        self.assertEqual(n["entries_without_p"],12)
        self.assertEqual(n["native_runs_both_images"],240)
        self.assertEqual(n["total_cross_value_pairs_across_stubs"],297)
        self.assertEqual((n["equal_masked_bracket_count"],n["equal_other_last_write_map_count"],n["equal_summary_count"]),(0,0,0))
        for s,t in n["per_stub_cross_value_comparisons"].items():
            self.assertEqual(sum(v["pairs"] for v in t.values()),99)
            for key,count,mindiff in (("20/37",3,81),("20/40",24,24),("37/40",72,3)):
                self.assertEqual(t[key]["pairs"],count)
                self.assertEqual(t[key]["minimum_shared_other_changed"],mindiff)
                self.assertEqual(t[key]["same_other_last_write_map"],0)
            self.assertEqual(t["20/37"]["same_dispatch_family_pairs"],3)
            self.assertEqual(t["20/37"]["same_family_minimum_shared_other_changed"],81)
    def test_no_actual_period(self):
        self.assertEqual(self.native["physical_period_observations_ORCUS"],0)
        self.assertFalse(self.native["sensorlock_verified"])
        self.assertFalse(self.native["actuator_allowed"])
        self.assertEqual(self.native["W121_existing_fixture"]["capture_kind"],"synthetic")
        self.assertEqual(self.native["HY41_existing_fit"]["two_points"]["residual_rms_us"],0.0)
        self.assertEqual(self.native["two_points_interpolation_dof"],0)
    def test_w134_modes_are_separate_strata(self):
        # All numbers below are deliberately synthetic, only trace labels
        # are imported. This checks how externally supplied labels are grouped.
        native=self.native["native"]["trace_labels_not_device_states"]
        rows=[]
        labels=["dispatch_4_0","dispatch_4_1","dispatch_6_0"]
        for i,entry in enumerate(labels):
            rows.append(row(i,native[entry]["observed_p"],30+i*10,source_kind="orcus_external",
                 firmware_sha256=a.W134,native_entry=entry,native_binding_evidence="fixture labels only"))
        out=a.audit_dataset(dataset(rows),native)
        self.assertEqual(out["invalid"],[])
        self.assertEqual(out["strata_count"],3)
        self.assertTrue(all(g["fit"] is None for g in out["groups"]))
        self.assertFalse(out["hardware_verified"])
    def test_orcus_missing_wrong_native_binding(self):
        native=self.native["native"]["trace_labels_not_device_states"]
        r=row(0,40,50,source_kind="orcus_external",firmware_sha256=a.W134)
        out=a.audit_dataset(dataset([r]),native)
        self.assertTrue(out["invalid"])
        r.update(native_entry="dispatch_4_0",native_binding_evidence="fixture wrong P")
        self.assertTrue(a.audit_dataset(dataset([r]),native)["invalid"])

class MathTests(unittest.TestCase):
    def test_two_points_no_validation(self):
        fit=a.fit([(20,25.0,0.25),(40,50.0,0.30)])
        self.assertAlmostEqual(fit["descriptive_slope_us_per_p"],1.25)
        self.assertAlmostEqual(fit["descriptive_intercept_us"],0.0)
        self.assertAlmostEqual(fit["level_mean_residual_rms_us"],0)
        self.assertEqual(fit["lack_of_fit_df"],0)
        self.assertAlmostEqual(fit["slope_worst_case_bound_us_per_p"],(0.25+0.30)/20)
        self.assertGreater(fit["intercept_worst_case_bound_us"],0)
    def test_confounded_models_same_points(self):
        # Same observations with either slope 1.25 and zero contextual
        # shifts, or slope 0.50 plus unknown contextual offsets.
        x=[20,40];y=[25.,50.]
        for k in [1.25,0.50,0.0,-0.25]:
            shifts=[f-k*p for p,f in zip(x,y)]
            self.assertEqual([k*p+s for p,s in zip(x,shifts)],y)
        rows=[row(0,20,25),row(1,40,50)]
        rows[1]["context"]["profile"]="different synthetic context"
        result=a.audit_dataset(dataset(rows),{})
        self.assertEqual(result["strata_count"],2)
        self.assertTrue(all(g["fit"] is None for g in result["groups"]))
    def test_bound_contains_all_corners(self):
        for levels in [[(20,25,0.20),(40,50,0.30)],
                       [(20,25,0.25),(30,37,0.30),(40,50,0.35),(50,63,0.20)]]:
            f=a.fit(levels)
            for signs in itertools.product((-1,1),repeat=len(levels)):
                shifted=[(p,y+s*u,0.) for (p,y,u),s in zip(levels,signs)]
                ff=a.fit(shifted)
                self.assertLessEqual(abs(ff["descriptive_slope_us_per_p"]-f["descriptive_slope_us_per_p"]),
                                     f["slope_worst_case_bound_us_per_p"]+1e-10)
                self.assertLessEqual(abs(ff["descriptive_intercept_us"]-f["descriptive_intercept_us"]),
                                     f["intercept_worst_case_bound_us"]+1e-10)
                for testp in [17,25,50,55]:
                    pred,bound=a.estimate(levels,testp)
                    actual,_=a.estimate(shifted,testp)
                    self.assertLessEqual(abs(actual-pred),bound+1e-10)
    def test_raw_interval_count_not_independent_repetitions(self):
        r=row(0,20,25)
        _,before=a.validate(r,{})
        r["period"]["intervals"]=60000
        _,after=a.validate(r,{})
        self.assertEqual(before["bound"],after["bound"])
    def test_period_bound_includes_scale_and_two_endpoints(self):
        r=row(0,20,100.0)
        r["calibration"]["clock_scale_bound_ppm"]=1000
        r["calibration"]["per_edge_bound_ns"]=100
        _,v=a.validate(r,{})
        expected=max(100-r["period"]["min_us"],r["period"]["max_us"]-100)+0.2+r["period"]["max_us"]*0.001
        self.assertAlmostEqual(v["bound"],expected)

class DataTests(unittest.TestCase):
    def test_valid_repeated_with_novel_holdout(self):
        out=a.audit_dataset(dataset(testdata()),{})
        self.assertFalse(out["hardware_verified"])
        self.assertTrue(out["never_authorizes_actuator"])
        g=out["groups"][0]
        self.assertEqual(g["status"],"descriptive_line_not_refuted_in_sampled_context_only")
        self.assertEqual(g["source_kind"],"synthetic")
        self.assertEqual(g["exposure_mapping_self_reported"],"unverified")
        self.assertTrue(g["fit"]["two_level_line_is_exact_interpolation"])
        self.assertTrue(all(v["novel_level"] for v in g["heldout"]))
    def test_refuted_by_holdout(self):
        out=a.audit_dataset(dataset(testdata(heldout_period=60)),{})
        self.assertEqual(out["groups"][0]["status"],"descriptive_line_refuted_by_heldout_bound")
    def test_same_level_holdout_not_model_shape_check(self):
        out=a.audit_dataset(dataset(testdata(heldout_period=37.5,heldout_p=30)),{})
        g=out["groups"][0]
        self.assertTrue(g["status"].startswith("descriptive_only"))
        self.assertTrue(all(not v["novel_level"] for v in g["heldout"]))
    def test_no_predeclared_split(self):
        out=a.audit_dataset(dataset(testdata(),False),{})
        self.assertTrue(out["groups"][0]["status"].startswith("descriptive_only"))
    def test_missing_repeat_and_holdout(self):
        r=[row(0,20,25),row(1,30,37.5),row(2,40,50,"heldout")]
        out=a.audit_dataset(dataset(r),{})
        self.assertTrue(out["groups"][0]["status"].startswith("descriptive_only"))
    def test_source_clock_and_context_never_pool(self):
        for field in ["source_kind","device_instance","firmware_sha256","context.surface","calibration.optical_clock_id"]:
            rows=[row(0,20,25),row(1,40,50)]
            if "." in field:
                parent,key=field.split(".");rows[1][parent][key]="other-context"
            else:
                rows[1][field]="reference_board" if field=="source_kind" else hashid(field)
            out=a.audit_dataset(dataset(rows),{})
            with self.subTest(field=field):
                self.assertEqual(out["invalid"],[])
                self.assertEqual(out["strata_count"],2)
                self.assertTrue(all(g["fit"] is None for g in out["groups"]))
    def test_duplicates_not_independent(self):
        for name in ("sample_id","acquisition_id","raw_trace_sha256"):
            rows=testdata();rows[-1][name]=rows[0][name]
            with self.subTest(name=name):
                out=a.audit_dataset(dataset(rows),{})
                self.assertTrue(out["invalid"])
                self.assertEqual(out["groups"],[])
    def test_bad_metadata_fails_closed(self):
        for parent,key,bad in [
            (None,"p",True),(None,"p",-1),(None,"p",256),(None,"firmware_sha256","bad"),
            ("context","surface","unknown"),("period","unit","ms"),("period","median_us",float("nan")),
            ("period","min_us",999),("period","intervals",199),("period","long_intervals",1),
            ("period","short_intervals",1),("period","continuous",False),("period","role","idle"),
            ("calibration","source","MOTION"),("calibration","documented",False),
            ("calibration","positive_reference_checked",False),("calibration","per_edge_bound_ns",-1),
            ("calibration","clock_scale_bound_ppm",None),("calibration","clock_scale_bound_ppm",float("inf")),
            ("calibration","optical_clock_id",""),("calibration","exposure_mapping","independently_documented"),
        ]:
            rows=testdata();target=rows[-1] if parent is None else rows[-1][parent];target[key]=bad
            with self.subTest(parent=parent,key=key):
                out=a.audit_dataset(dataset(rows),{})
                self.assertTrue(out["invalid"])
                self.assertEqual(out["groups"],[])
    def test_json_reject_nonfinite_and_duplicates(self):
        for x in [b'{"p":NaN}',b'{"p":Infinity}',b'{"p":1,"p":2}']:
            with self.assertRaises(ValueError):
                a.parse_json(x)
    def test_no_rows(self):
        out=a.audit_dataset(dataset([]),{})
        self.assertEqual(out["groups"],[])
        self.assertFalse(out["hardware_verified"])
if __name__=="__main__":
    unittest.main(verbosity=2)
