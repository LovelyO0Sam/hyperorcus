"""Unit tests for the stock 07:40 timing bracket audit; no device access."""

import unittest

from phase_sensor_timing_gate_audit import audit, bracket_from_events


def w(page, reg, value, site="0x1000"):
    return {"op": "write", "page": page, "reg": reg, "value": value, "site": site}


def valid_trace():
    return [
        w(7, 0x7F, 0x07),
        w(7, 0x40, 0x41),
        w(7, 0x41, 0x0F),
        w(7, 0x42, 0x28),
        w(7, 0x43, 0x00),
        w(0, 0x42, 0xA5),
        w(7, 0x40, 0x40),
    ]


class BracketTests(unittest.TestCase):
    def test_valid_bracket(self):
        b = bracket_from_events(valid_trace())
        self.assertTrue(b["opens_with_bit0_set"])
        self.assertTrue(b["closes_with_bit0_clear"])
        self.assertTrue(b["base_bits_unchanged"])
        self.assertEqual(b["period_values"], ["0x28"])
        self.assertTrue(b["period_inside_bracket"])

    def test_rejects_missing_close(self):
        with self.assertRaises(AssertionError):
            bracket_from_events(valid_trace()[:-1])

    def test_rejects_wrong_open_value(self):
        t = valid_trace()
        t[1]["value"] = 0x40
        with self.assertRaises(AssertionError):
            bracket_from_events(t)

    def test_rejects_period_write_before_open(self):
        t = valid_trace()
        t.insert(1, w(7, 0x42, 0x28))
        with self.assertRaises(AssertionError):
            bracket_from_events(t)

    def test_rejects_extra_reg40_write(self):
        t = valid_trace()
        t.insert(3, w(7, 0x40, 0x41))
        with self.assertRaises(AssertionError):
            bracket_from_events(t)

    def test_reads_do_not_count_as_bank7_writes(self):
        t = valid_trace()
        t.insert(3, {"op": "read", "page": 7, "reg": 0x40, "value": 0, "site": "0x1000"})
        b = bracket_from_events(t)
        self.assertEqual(b["writes_while_bank7_selected"], 5)


class OfflineAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = audit(None)

    def test_all_three_stubbed_read_values_are_covered(self):
        self.assertEqual(
            [r["read_stub_value"] for r in self.result["runs"]],
            ["0x00", "0xA5", "0xFF"],
        )

    def test_all_captured_scripts_have_stock_bracket(self):
        s = self.result["summary"]
        self.assertEqual(s["captured_nonempty_scripts"], 84)
        self.assertEqual(s["scripts_with_07_40_1_to_0_bracket"], 84)
        self.assertTrue(s["all_timing_writes_inside_bracket"])
        self.assertEqual(s["07_40_only_values"], ["0x41", "0x40"])

    def test_stock_images_and_absence_of_hardware_are_explicit(self):
        self.assertEqual(
            self.result["stock_image_sha256"],
            "a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed",
        )
        self.assertFalse(self.result["hardware_touched"])
        self.assertFalse(self.result["firmware_generated"])

    def test_complete_timing_triples_are_pinned(self):
        self.assertEqual(
            self.result["summary"]["complete_timing_triples_07_42_06_53_06_62"],
            [
                ["0x14", "0x03", "0x02"],
                ["0x25", "0x01", "0x01"],
                ["0x28", "0x01", "0x01"],
                ["0x28", "0x03", "0x01"],
            ],
        )

    def test_interpretation_does_not_claim_exposure_control(self):
        unknown = self.result["interpretation"]["not_established"]
        self.assertTrue(unknown)
        self.assertTrue(any("exposure" in item.lower() for item in unknown))


if __name__ == "__main__":
    unittest.main()
