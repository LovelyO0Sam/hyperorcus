"""Synthetic validation; no physical capture, no sensor or HID access."""
import copy
import math
import random
import unittest
from analyze import analyze, interval_rank, meta_errors, binomial_tail, audit_legacy

def properties(periods=(2,20),rate=4000,n=12):
    return dict(
        schema="ORCUS-count-alias-v1",source_kind="synthetic",units="ns",
        measurement_point="individual_usb_data_payload",reference_units="physical_displacement_calibrated_to_counts",
        complete_report_stream=True,includes_zero_reports=True,signed_xy=True,
        reference_common_clock=True,reference_same_report_window=True,independently_calibrated=True,
        independent_sweep_starts=True,predeclared_analysis=True,no_saturation=True,
        no_direction_reversal=True,constant_speed_mechanical_fixture=True,no_host_coalescing=True,
        device_identity="synthetic model, not ORCUS",firmware_identity="synthetic only",
        fixture_identity="synthetic positive/negative control",reference_calibration_id="simulation exact",
        bus_timestamp_method="synthetic grid",acquisition_record_id="synthetic test",
        polling_hz=rate,bus_interval_tolerance_ns=2500,timestamp_uncertainty_ns=100,
        reference_alignment_uncertainty_ns=0,
        reference_displacement_uncertainty_counts=.1,report_quantization_bound_counts=1,
        meaningful_deficit_fraction=.05,periods_reports=list(periods),
        sweep_ids=[f"s{i:02}" for i in range(n)]
    )

def records(m,fps=19800,counts=100,nrows=None,resample=False,noise=0,
            var_speed=False,drift=False,random_bursts=False,reverse=True):
    rate=m["polling_hz"]
    interval=10**9//rate
    nrows=nrows or max(1024,32*max(m["periods_reports"]))
    for s,sid in enumerate(m["sweep_ids"]):
        rng=random.Random(9102+s)
        phase=rng.random()/fps
        sign=-1 if reverse and s%2 else 1
        pos=lambda t:counts*rate*t+(counts*.12*rate/(2*math.pi*11))*math.sin(2*math.pi*11*t) if var_speed else counts*rate*t
        # Quantize cumulative position, then difference. No independent per-report rounding.
        def sample(t):
            # A drifting free-running frame clock; intentionally not one phase per beat.
            f=fps*(1+.001*t) if drift else fps
            return round(pos(math.floor((t-phase)*f)/f+phase))
        prev=sample(0) if not resample else round(pos(0))
        for i in range(nrows):
            t=(i+1)/rate
            nxt=sample(t) if not resample else round(pos(t))
            dx=nxt-prev
            prev=nxt
            ref=pos(t)-pos(i/rate)
            if noise:dx+=rng.randint(-noise,noise)
            if random_bursts and rng.random()<.01:dx+=rng.choice((-20,20))
            yield dict(sweep_id=sid,report_index=str(i),t_ns=str((i+1)*interval),
                       dx=str(sign*dx),dy="0",ref_dx=str(sign*ref),ref_dy="0")

def run(m,**kw):
    return analyze(m,records(m,**kw))

class AliasTests(unittest.TestCase):
    def test_xbab_19800_4000(self):
        r=run(properties(),fps=19800)
        self.assertTrue(r["qualified"])
        self.assertIn(20,r["periodic_deficit_candidates"])
        q=next(x for x in r["results"] if x["period_reports"]==20)
        self.assertAlmostEqual(q["candidate_beat_hz"],200)
        self.assertAlmostEqual(q["period_ms"],5)
        self.assertGreater(q["persistent_deficit_lower"],.15)
        self.assertLess(q["familywise_positive_p"],.05)
        self.assertFalse(r["count_uniformity_falsified_under_declared_fixture"])
        self.assertFalse(r["sensorlock_verified"])
    def test_20k_8k(self):
        r=run(properties((2,4),8000),fps=20000)
        self.assertIn(2,r["periodic_deficit_candidates"])
        self.assertGreater(r["results"][0]["persistent_deficit_lower"],.30)
    def test_free_integer_phase_unobservable(self):
        r=run(properties(),fps=20000)
        self.assertEqual(r["bounded_negative_periods"],[2,20])
        self.assertFalse(r["no_aliasing_proven"])
    def test_resampling_unobservable(self):
        r=run(properties(),fps=19800,resample=True)
        self.assertEqual(r["bounded_negative_periods"],[2,20])
        self.assertFalse(r["sensorlock_verified"])
    def test_multiple_testing_63(self):
        r=run(properties(tuple(range(2,65))),fps=19800)
        self.assertTrue(r["qualified"])
        self.assertIn(20,r["periodic_deficit_candidates"])
        q=next(x for x in r["results"] if x["period_reports"]==20)
        self.assertLess(q["familywise_positive_p"],.05)
        self.assertEqual(r["median_interval_order_statistic_rank"],1)
    def test_low_counts(self):
        r=run(properties(),counts=5)
        self.assertFalse(r["qualified"])
        self.assertIn("quantization",r["reasons"][0])
    def test_wide_uncertainty_cannot_exclude(self):
        m=properties()
        m["reference_displacement_uncertainty_counts"]=5
        r=run(m,resample=True)
        self.assertFalse(r["bounded_negative_periods"])
        self.assertFalse(r["periodic_deficit_candidates"])
    def test_variable_speed_fails(self):
        r=run(properties(),var_speed=True)
        self.assertFalse(r["qualified"])
        self.assertIn("speed",r["reasons"][0])
    def test_reference_y_fails(self):
        m=properties();rows=list(records(m))
        rows[100]["ref_dy"]="10"
        self.assertFalse(analyze(m,rows)["qualified"])
    def test_missing_report(self):
        m=properties();rows=list(records(m));del rows[99]
        self.assertFalse(analyze(m,rows)["qualified"])
    def test_timestamp_gap(self):
        m=properties();rows=list(records(m))
        rows[99]["t_ns"]=str(int(rows[99]["t_ns"])+10000)
        r=analyze(m,rows)
        self.assertFalse(r["qualified"])
        self.assertIn("bus report",r["reasons"][0])
    def test_duplicate_timestamp(self):
        m=properties();rows=list(records(m));rows[99]["t_ns"]=rows[98]["t_ns"]
        self.assertFalse(analyze(m,rows)["qualified"])
    def test_duplicate_index(self):
        m=properties();rows=list(records(m));rows[99]["report_index"]="98"
        self.assertFalse(analyze(m,rows)["qualified"])
    def test_reordered_sweeps(self):
        m=properties();rows=list(records(m));rows[0],rows[-1]=rows[-1],rows[0]
        self.assertFalse(analyze(m,rows)["qualified"])
    def test_unknown_sweep(self):
        m=properties();rows=list(records(m));rows[0]["sweep_id"]="undeclared"
        self.assertFalse(analyze(m,rows)["qualified"])
    def test_short_run_whole_capture_rejected(self):
        r=run(properties(),nrows=100)
        self.assertFalse(r["qualified"])
    def test_insufficient_runs_rejected(self):
        m=properties(n=11)
        self.assertTrue(meta_errors(m))
    def test_nonfinite_reference(self):
        m=properties();rows=list(records(m));rows[50]["ref_dx"]="nan"
        self.assertFalse(analyze(m,rows)["qualified"])
    def test_saturation(self):
        m=properties();rows=list(records(m));rows[12]["dx"]="32767"
        self.assertFalse(analyze(m,rows)["qualified"])
    def test_confounded_host_time(self):
        m=properties();m["measurement_point"]="host_dispatch";m["no_host_coalescing"]=False
        self.assertFalse(run(m)["qualified"])
    def test_missing_ref_alignment(self):
        m=properties();m["reference_common_clock"]=False
        self.assertFalse(run(m)["qualified"])
    def test_unregistered_selective_periods(self):
        m=properties();m["predeclared_analysis"]=False
        self.assertFalse(run(m)["qualified"])
    def test_bad_units(self):
        m=properties();m["units"]="us"
        self.assertFalse(run(m)["qualified"])
    def test_too_coarse_clock(self):
        m=properties();m["timestamp_uncertainty_ns"]=9000
        self.assertFalse(run(m)["qualified"])
    def test_uncertainty_absent(self):
        m=properties();del m["reference_calibration_id"]
        self.assertFalse(run(m)["qualified"])
    def test_period_duplicates(self):
        m=properties((2,2))
        self.assertTrue(meta_errors(m))
    def test_random_noise_control(self):
        r=run(properties(),resample=True,noise=7,random_bursts=True)
        self.assertFalse(r["periodic_deficit_candidates"])
    def test_drift_not_frame_proof(self):
        r=run(properties(),fps=19800,drift=True)
        self.assertTrue(r["qualified"])
        self.assertFalse(r["frame_rate_measured"])
        self.assertFalse(r["no_aliasing_proven"])
    def test_phase_switch_holdout(self):
        m=properties((2,),8000);rows=list(records(m,fps=20000))
        for row in rows:
            if int(row["report_index"])>=520:
                # flip alternating contrast in latter holdout half
                sign=1 if float(row["ref_dx"])>0 else -1
                row["dx"]=str(200*sign-int(row["dx"]))
        r=analyze(m,rows)
        self.assertFalse(r["periodic_deficit_candidates"])
        self.assertFalse(r["bounded_negative_periods"])
    def test_declaration_of_perfect_physical_calibration_rejected(self):
        m=properties();m["source_kind"]="controlled_mechanical"
        self.assertTrue(meta_errors(m))
    def test_oversized_number_metadata(self):
        m=properties();m["reference_displacement_uncertainty_counts"]=10**500
        self.assertTrue(meta_errors(m))
    def test_small_periodic_speed_ripple_corrected_by_reference(self):
        m=properties((2,20),4000);rows=list(records(m,resample=True))
        for row in rows:
            i=int(row["report_index"])
            sign=1 if float(row["ref_dx"])>0 else -1
            ripple=3 if i%2 else -3
            row["ref_dx"]=str(sign*(100+ripple))
            row["dx"]=str(sign*(100+ripple))
        r=analyze(m,rows)
        self.assertEqual(r["periodic_deficit_candidates"],[])
        self.assertEqual(r["bounded_negative_periods"],[2,20])
    def test_periodic_noise_is_indistinguishable_from_alias_counts(self):
        m=properties((2,),8000);rows=list(records(m,resample=True))
        for row in rows:
            i=int(row["report_index"])
            sign=1 if float(row["ref_dx"])>0 else -1
            row["dx"]=str(sign*(100+(20 if i%2 else -20)))
        r=analyze(m,rows)
        self.assertEqual(r["periodic_deficit_candidates"],[2])
        self.assertFalse(r["mechanism_identified"])
        self.assertFalse(r["sensorlock_verified"])
    def test_confidence_exact(self):
        self.assertEqual(interval_rank(12,63),1)
        self.assertEqual(interval_rank(12,2),2)
        self.assertAlmostEqual(binomial_tail(12,12),1/4096)

if __name__=="__main__":unittest.main(verbosity=2)

