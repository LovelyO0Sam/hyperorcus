"""Offline tests for DEEPSEEK-FRAME-LAB evidence and contracts."""
from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"


class TestDeepSeekFrameLab(unittest.TestCase):
    def test_stock_audit(self):
        d = json.loads((EVIDENCE / "sensor_stock_audit.json").read_text(encoding="utf8"))
        s = d["summary"]
        self.assertEqual(s["stock_sha256"],
                         "a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed")
        self.assertEqual(s["cases_total"], 84)
        self.assertTrue(s["bracket_span_summary"]["all_cases_two_writes"])
        self.assertTrue(s["bracket_span_summary"]["all_open_0x41_close_0x40"])
        self.assertEqual(s["bracket_span_summary"]["bank7_regs_outside_bracket"], [])
        self.assertGreaterEqual(len(s["bracket_span_summary"]["pages_written_inside_bracket"]), 12)
        self.assertEqual(s["motion_sync_write_cases"], 0)
        self.assertEqual(s["frame_reg_0153_read_cases"], 0)
        # Startup bracket encloses the whole config body, not a per-frame pulse.
        startup = [c for c in d["cases"] if c["name"] == "stock_startup" and c["stub"] == "0x00"][0]
        self.assertGreater(startup["bracket"]["write_events_between"], 200)
        self.assertIn("07:42", startup["timing"])

    def test_edge_contract(self):
        d = json.loads((EVIDENCE / "edge_count_contract.json").read_text(encoding="utf8"))
        self.assertTrue(d["model_only"])
        self.assertEqual(d["mmio_accesses"], 0)
        self.assertEqual(d["cases"], 781)
        self.assertEqual(d["channel"], 3)
        self.assertEqual(d["ccs"], [7, 13, 14])
        self.assertEqual(d["unrecoverable_timestamps_in_multi_edge_case"], 2)
        self.assertFalse(d["hardware_verified"])

    def test_motion_model(self):
        d = json.loads((EVIDENCE / "motion_hypotheses.json").read_text(encoding="utf8"))
        self.assertTrue(d["model_only"])
        p = d["recipes"]["dot_w60_sync_profile (19,03,03)"]
        self.assertEqual(p["min_period_us"], 93.75)
        self.assertIn("4/3", p["frames_per_125us"])
        self.assertIn("H2_hypothetical_per_frame_exposure_pulse", d["hypotheses"])

    def test_closed_loop_contract(self):
        d = json.loads((EVIDENCE / "closed_loop_model.json").read_text(encoding="utf8"))
        self.assertTrue(d["model_only"])
        self.assertEqual(d["mmio_accesses"], 0)
        by = {c["name"]: c for c in d["cases"]}
        self.assertEqual(by["multi_edge_20k_pulse"]["multi_edge_rejected"], 1000)
        self.assertEqual(by["multi_edge_20k_pulse"]["votes"], 0)
        self.assertTrue(by["stationary_restore"]["frozen"])
        self.assertTrue(by["stationary_restore"]["restore_due"])
        self.assertEqual(by["guard_band_sweep"]["guard_violations"], 0)

    def test_fanout_gate(self):
        d = json.loads((EVIDENCE / "fanout_gate_audit.json").read_text(encoding="utf8"))
        self.assertTrue(d["offline_static_only"])
        self.assertEqual(d["mmio_accesses"], 0)
        self.assertTrue(all(d["checks"].values()))
        self.assertEqual(d["literal_hits"]["timer133_base_0x5F9B3000"], [])
        self.assertTrue(d["timer133_dtsi"]["interrupts"].startswith("435"))
        self.assertEqual(d["register_offsets"]["DPPIC_CHENSET"], "0x00000504")

    def test_references(self):
        d = json.loads((HERE / "references.json").read_text(encoding="utf8"))
        self.assertEqual(d["stock_orcus"]["sha256"],
                         "a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed")
        self.assertEqual(d["dot_latest_source"]["sha256"],
                         "d4efaa18b6ee36ff54781800d8128eae376386cbca35737b1744fb069cbee0bf")

    def test_no_device_imports(self):
        # The offline scripts must not import HID/serial/device libraries.
        import re
        pattern = re.compile(r"^\s*(import|from)\s+(hid|serial|usb)\b", re.M)
        for name in ("sensor_stock_audit.py", "fanout_gate_audit.py",
                     "edge_count_contract.py", "motion_hypotheses.py",
                     "closed_loop_model.py"):
            text = (HERE / name).read_text(encoding="utf8")
            self.assertIsNone(pattern.search(text), f"{name} imports a device library")


if __name__ == "__main__":
    unittest.main()
