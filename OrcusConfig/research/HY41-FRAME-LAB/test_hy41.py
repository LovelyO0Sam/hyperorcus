"""HY41 falsification / invariant tests. Offline only, standard library."""
from __future__ import annotations

import json
import math
import unittest
from pathlib import Path

import hy41_core as H

HERE = Path(__file__).resolve().parent
KB = (62.5 - (-0.156)) / 0x25


def obs(t_read: float, t_edge: float | None, slot: int, epoch: int = 1,
        **kw) -> H.Observation:
    return H.Observation(
        t_read=t_read, t_edge=t_edge,
        edge_count=1 if t_edge is not None else 0,
        microframe_id=slot, frame_id=slot, epoch=epoch,
        source=kw.pop("source", "hw_dppi3"),
        mode_known=kw.pop("mode_known", True),
        lease_valid=kw.pop("lease_valid", True),
        uncertainty_us=kw.pop("uncertainty_us", 0.2),
        rf_slot_ok=kw.pop("rf_slot_ok", True),
        bank1_dwell_us=kw.pop("bank1_dwell_us", 0.0),
        read_timer_regrid=kw.pop("read_timer_regrid", False),
    )


def feed_clean(gate: H.FeedbackGate, n: int = 8, start: int = 0,
               poll: float = 125.0, t_edge_offset: float = 30.0) -> dict:
    res = None
    for k in range(start, start + n):
        t = 1000.0 + k * poll
        res = gate.observe(obs(t, t - t_edge_offset, k, gate.epoch))
    return res


class TestCalibrationGate(unittest.TestCase):
    def test_default_blocks_six_reasons(self):
        c = H.Calibration()
        self.assertFalse(c.actuator_allowed)
        self.assertEqual(len(c.block_reasons), 6)

    def test_each_missing_field_blocks(self):
        kw = dict(k_us_per_p=1.69, b_us=-0.156, step_uncertainty_us=0.05,
                  exposure_mapping_verified=True, mapping_device="ORCUS-W134",
                  same_clock_verified=True, optical_uncertainty_ns=200)
        self.assertTrue(H.Calibration(**kw).actuator_allowed)
        for key, bad in (("k_us_per_p", None), ("b_us", None),
                         ("step_uncertainty_us", 0.8),
                         ("exposure_mapping_verified", False),
                         ("mapping_device", "PAW3950-OTHER-BOARD"),
                         ("same_clock_verified", False),
                         ("optical_uncertainty_ns", 900)):
            c = H.Calibration(**{**kw, key: bad})
            self.assertFalse(c.actuator_allowed, key)
            self.assertTrue(c.block_reasons, key)


class TestFeedbackGate(unittest.TestCase):
    def setUp(self):
        self.gate = H.FeedbackGate(H.calibrated_for_orcus(k=KB, b=-0.156,
                                                          envelope="synthetic_pm1"))

    def test_needs_eight_clean_frames(self):
        for k in range(7):
            r = self.gate.observe(obs(1000 + k * 125, 1000 + k * 125 - 30, k))
            self.assertFalse(r["qualified"])
        r = self.gate.observe(obs(1000 + 7 * 125, 1000 + 7 * 125 - 30, 7))
        self.assertTrue(r["qualified"])

    def test_rejections(self):
        feed_clean(self.gate, 8)
        cases = [
            ("mode_unknown", dict(mode_known=False)),
            ("observable_not_independently_qualified", dict(source="motion_gpio")),
            ("observable_not_independently_qualified", dict(source="reg_0153")),
            ("observable_not_independently_qualified", dict(lease_valid=False)),
            ("uncertainty_above_500ns", dict(uncertainty_us=0.6)),
            ("bank1_dwell_forbidden", dict(bank1_dwell_us=115.0)),
            ("unretimed_regrid_forbidden", dict(read_timer_regrid=True)),
            ("rf_slot_slip", dict(rf_slot_ok=False)),
            ("frame_id_gap_or_harmonic_slip", dict()),
            ("edge_outside_window", dict()),
            ("non_monotonic_time", dict()),
            ("microframe_gap", dict()),
            ("epoch_mismatch", dict()),
        ]
        t = 1000 + 8 * 125
        for _i, (want, kw) in enumerate(cases):
            self.setUp()  # each negative case starts from the same clean qualified state
            feed_clean(self.gate, 8)
            slot = 8
            if want == "frame_id_gap_or_harmonic_slip":
                o = obs(t, t - 30, slot, self.gate.epoch)
                o.frame_id = self.gate.last_frame_id + 2
            elif want == "edge_outside_window":
                o = obs(t, t - 1200, slot, self.gate.epoch)
            elif want == "non_monotonic_time":
                o = obs(self.gate.last_t_read - 10, t - 80, slot, self.gate.epoch)
            elif want == "microframe_gap":
                o = obs(t, t - 30, slot + 5, self.gate.epoch)
            elif want == "epoch_mismatch":
                o = obs(t, t - 30, slot, self.gate.epoch + 1)
            else:
                o = obs(t, t - 30, slot, self.gate.epoch, **kw)
            r = self.gate.observe(o)
            self.assertFalse(r["admit"], (want, r))
            self.assertEqual(r["reason"], want, (want, r))
            self.assertFalse(self.gate.qualified)

    def test_pause_preserves_slot_continuity_but_clears_qualification(self):
        feed_clean(self.gate, 10)
        t = 1000 + 10 * 125
        r = self.gate.pause_slot(obs(t, None, 10))
        self.assertIsNone(r)
        self.assertFalse(self.gate.qualified)
        self.assertEqual(self.gate.last_microframe_id, 10)
        # Next edge slot 11 continues cleanly; only 1-streak, not qualified yet.
        r = self.gate.observe(obs(t + 125, t + 95, 11))
        self.assertTrue(r["admit"])
        self.assertEqual(r["streak"], 1)


class TestServoSafety(unittest.TestCase):
    def test_write_guard_and_bracket(self):
        cal = H.calibrated_for_orcus(k=KB, b=-0.156, envelope="synthetic_pm1")
        s = H.FrameServo(cal, 1, "HY41-SAFE")
        feed_clean(s.gate, 8)
        t = 1000 + 8 * 125
        # Predicted edge 2us ahead -> inside [-10,+4] guard window
        r = s._write(0x26, t, t - 30, t + 2, False, True)
        self.assertIsNone(r["p_write"])
        self.assertEqual(r["reason"], "edge_write_guard")
        self.assertEqual(s.st.guard_defers, 1)
        # Predicted edge 20us ahead -> allowed, native 07:40 bracket preserved
        r = s._write(0x26, t, t - 30, t + 20, False, True)
        self.assertEqual(r["p_write"], 0x26)
        self.assertEqual(r["bracket"], "07:40=0x41;07:42=0x26;07:40=0x40")

    def test_nonblocking_bus_lease_and_native_envelope(self):
        cal = H.calibrated_for_orcus(k=KB, b=-0.156, envelope="native")
        s = H.FrameServo(cal, 1, "HY41-SAFE")
        feed_clean(s.gate, 8)
        t = 1000 + 8 * 125
        r = s._write(0x26, t, t - 30, t + 20, True, True)
        self.assertEqual(r["reason"], "bus_lease_busy_nonblocking")
        r = s._write(0x26, t, t - 30, t + 20, False, True)
        self.assertEqual(r["reason"], "outside_native_p_envelope")

    def test_unknown_outcome_quarantines(self):
        cal = H.calibrated_for_orcus(k=KB, b=-0.156, envelope="synthetic_pm1")
        s = H.FrameServo(cal, 1, "HY41-SAFE")
        feed_clean(s.gate, 8)
        s.on_unknown_write_outcome()
        self.assertTrue(s.st.quarantine)
        self.assertIsNone(s.st.cur_p)
        self.assertFalse(s.actuator_allowed)
        t = 1000 + 8 * 125
        r = s._write(0x26, t, t - 30, t + 20, False, True)
        self.assertIsNone(r["p_write"])

    def test_frame_stop_and_mode_change_require_requalification(self):
        cal = H.calibrated_for_orcus(k=KB, b=-0.156, envelope="synthetic_pm1")
        s = H.FrameServo(cal, 1, "HY41-SAFE")
        feed_clean(s.gate, 10)
        e0 = s.gate.epoch
        s.on_frame_stop()
        self.assertEqual(s.gate.epoch, e0 + 1)
        self.assertIsNone(s.st.cur_p)
        self.assertFalse(s.gate.qualified)
        s.on_mode_change(0x14, 2)
        self.assertEqual(s.gate.epoch, e0 + 2)
        self.assertEqual(s.st.p_nom, 0x14)
        self.assertEqual(s.poll_us, 250.0)

    def test_f0_installed_w134_zero_writes_fuzz(self):
        for seed in range(30):
            cfg = H.PlantConfig(init_phase_us=10 + seed * 2, drift_ppm=(seed - 15) * 4,
                                seed=seed, rf_slip_rate=0.01)
            r = H.run_scenario(cfg, H.Calibration(), "HY41-SAFE", steps=200, seed=seed)
            self.assertEqual(r["writes"], 0, seed)
            self.assertTrue(any(
                k.startswith("calibration_gate:") and "ORCUS k_us_per_p_unmeasured" in k
                for k in r["reject_counts"]))

    def test_f1_native_envelope_no_fine_step(self):
        cal = H.calibrated_for_orcus(k=KB, b=-0.156, envelope="native")
        cfg = H.PlantConfig(k_us_per_p=KB, init_phase_us=50, seed=3)
        r = H.run_scenario(cfg, cal, "HY41-SAFE", steps=400)
        self.assertEqual(r["writes"], 0)


class TestEvidenceFixtures(unittest.TestCase):
    def test_integer_divisor_feasibility_transplanted_k(self):
        r = H.integer_divisor_feasibility(1.24888, -0.156)
        self.assertTrue(r["evaluable"])
        self.assertEqual(r["best_integer_fit"]["P"], "0x14")
        self.assertAlmostEqual(r["best_integer_fit"]["frames_per_poll"], 5)
        # Native P=0x25 is far from any integer divisor of 125us
        row = next(x for x in r["per_native_p"] if x["P"] == "0x25")
        self.assertAlmostEqual(row["frames_per_poll"], 2.71429, places=4)

    def test_f2_safe_converges_under_drift(self):
        cal = H.calibrated_for_orcus(k=KB, b=-0.156, envelope="synthetic_pm1")
        for drift in (50, -50):
            cfg = H.PlantConfig(k_us_per_p=KB, init_phase_us=50, drift_ppm=drift, seed=7)
            r = H.run_scenario(cfg, cal, "HY41-SAFE", steps=1000)
            self.assertTrue(r["locked_tail"], drift)
            self.assertLess(r["p99_abs_err_us"], 2.2, drift)
            self.assertGreater(r["writes"], 0)

    def test_f2_unsafe_counterexamples(self):
        cal = H.calibrated_for_orcus(k=KB, b=-0.156, envelope="synthetic_pm1")
        cfg = H.PlantConfig(k_us_per_p=KB, init_phase_us=50, drift_ppm=50,
                            pause_at=300, pause_reads=80,
                            frame_stop_at=700, frame_stop_reads=30,
                            rf_slip_rate=0.001, seed=7)
        safe = H.run_scenario(cfg, cal, "HY41-SAFE", steps=1000)
        probe = H.run_scenario(cfg, cal, "HY41-UNSAFE-PAUSE-PROBE", steps=1000)
        regrid = H.run_scenario(cfg, cal, "HY41-UNSAFE-REGRID", steps=1000)
        self.assertFalse(safe["long_frame_fault"])
        self.assertEqual(safe["double_reports"], 0)
        self.assertGreater(safe["reacquire"], 0)
        self.assertTrue(probe["long_frame_fault"])
        self.assertGreater(probe["bank1_probe_events"], 0)
        self.assertGreater(regrid["double_reports"], 100)
        self.assertEqual(regrid["writes"], 0)

    def test_f2_guard_disable_has_zero_defers(self):
        cal = H.calibrated_for_orcus(k=KB, b=-0.156, envelope="synthetic_pm1")
        cfg = H.PlantConfig(k_us_per_p=KB, init_phase_us=50, drift_ppm=50, seed=7)
        safe = H.run_scenario(cfg, cal, "HY41-SAFE", steps=600)
        noguard = H.run_scenario(cfg, cal, "HY41-UNSAFE-NOGUARD", steps=600)
        self.assertGreaterEqual(safe["guard_defers"], 0)
        self.assertEqual(noguard["guard_defers"], 0)

    def test_fit_frame_model(self):
        self.assertFalse(H.fit_frame_model([(0x25, 62.5)])["fitted"])
        self.assertFalse(H.fit_frame_model([(0x25, float("nan")), (0x28, 50.0)])["fitted"])
        r = H.fit_frame_model([(0x14, 24.82), (0x25, 46.0526), (0x28, 49.7992)])
        self.assertTrue(r["fitted"])
        self.assertAlmostEqual(r["k_us_per_p"], 1.24888, places=3)
        self.assertFalse(r["actuator_allowed"])

    def test_evidence_file_consistency(self):
        ev = json.loads((HERE / "hy41-evidence.json").read_text(encoding="utf8"))
        self.assertFalse(any(ev["hardware_status"].values()))
        self.assertEqual(ev["native_w134"]["native_0153_reads"], 0)
        for pol, r in ev["F0_calibration_gate_closed"]["results"].items():
            self.assertEqual(r["writes"], 0, pol)


if __name__ == "__main__":
    unittest.main(verbosity=2)
