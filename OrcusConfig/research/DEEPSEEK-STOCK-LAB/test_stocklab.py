"""Focused regression tests for the offline stock-firmware recovery lab."""
from __future__ import annotations

from pathlib import Path
import json
import unittest

import recover
import stocklab


HERE = Path(__file__).resolve().parent


class StockLabRecoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.master = stocklab.load_master()
        cls.views = stocklab.build_views()
        cls.raw = stocklab.recover_all()
        cls.result = recover.annotate(cls.raw, cls.master, cls.views)
        cls.rows = cls.result["functions"]
        cls.by_start = {row["start"]: row for row in cls.rows}
        cls.summary = cls.result["summary"]

    def test_inputs_are_pinned(self):
        self.assertEqual(
            self.views["mouse_cpurad"].facts["sha256"],
            "a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed",
        )
        self.assertEqual(
            self.views["receiver_cpurad"].facts["sha256"],
            "3c78ed550e27544dda29ad9ac573768f2088fd6fc899fa7114a72496266bf4d3",
        )
        self.assertEqual(
            stocklab.sha256(stocklab.MASTER_DIR / "master.json"),
            recover.MASTER_JSON_SHA256,
        )

    def test_v5_catalogue_shape_is_preserved(self):
        self.assertEqual(len(self.master["catalogue"]), 236)
        self.assertEqual(len(self.rows), 236)
        self.assertEqual(
            sum(1 for row in self.rows if row["image_role"] == "mouse_cpurad"),
            176,
        )
        self.assertEqual(
            sum(
                1
                for row in self.rows
                if row["image_role"] == "receiver_cpurad"
            ),
            60,
        )
        self.assertEqual(
            self.summary["master_v5"]["scope_counts"],
            {
                "bounded_entry_or_block": 155,
                "complete_trivial_getter": 1,
                "complete_trivial_return": 3,
                "external_boundary": 21,
                "localized_entry_without_span": 56,
            },
        )

    def test_every_entry_has_a_closed_body(self):
        self.assertEqual(
            self.summary["counts"]["cfg_closed_bodies"], 236
        )
        self.assertEqual(
            self.summary["counts"]["static_bytes_available"], 236
        )
        self.assertEqual(
            self.summary["counts"]["previously_no_span_now_cfg_closed"], 56
        )
        for row in self.rows:
            with self.subTest(entry=row["start"]):
                self.assertTrue(row["static_bytes_available"])
                self.assertTrue(row["cfg_closed_body"])
                self.assertEqual(row["unresolved"], [])
                self.assertGreater(row["instruction_count"], 0)
                self.assertGreater(row["span_bytes"], 0)
                self.assertEqual(
                    int(row["footprint_end"], 16) - int(row["start"], 16),
                    row["span_bytes"],
                )

    def test_body_delta_counts(self):
        self.assertEqual(
            self.summary["counts"]["recovery_delta_counts"],
            {
                "already_at_equivalent_closure": 52,
                "boundary_body_statically_extended": 21,
                "bounded_prefix_extended_to_cfg_closure": 107,
                "new_span_was_missing_in_v5": 56,
            },
        )
        self.assertEqual(
            self.summary["counts"]["previously_no_span_now_cfg_closed"], 56
        )

    def test_jump_tables(self):
        self.assertEqual(self.summary["counts"]["jump_tables"], 21)
        self.assertEqual(
            self.summary["counts"]["jump_table_kinds"],
            {"ldr pc pointer table": 3, "tbb": 12, "tbh": 6},
        )
        for table in self.summary["jump_tables"]:
            self.assertEqual(len(table["cases"]), table["bound"] + 1)
            self.assertLess(
                int(table["table_begin"], 16),
                int(table["table_end"], 16),
            )

    def test_wheel_worker_full_body_and_tables(self):
        row = self.by_start["0xe06b18c"]
        self.assertEqual(row["label"], "wheel_worker")
        self.assertEqual(row["span_bytes"], 3068)
        self.assertEqual(row["instruction_count"], 1083)
        self.assertEqual(len(row["jump_tables"]), 4)
        self.assertEqual(
            sorted(len(table["cases"]) for table in row["jump_tables"]),
            [4, 4, 7, 20],
        )
        self.assertEqual(row["footprint_end"], "0xe06bd88")
        self.assertEqual(
            [table["instruction"] for table in row["jump_tables"]],
            ["0xe06b1ba", "0xe06b83e", "0xe06b5b4", "0xe06b272"],
        )
        # The recovered body must include the V5 wheel case and its old prefix end.
        self.assertIn("0xe06b21a", row["addresses"])
        self.assertNotIn("0xe06b1be", row["addresses"])  # padding byte, not an instruction

    def test_receiver_worker_and_rate_apply_include_embedded_entries(self):
        worker = self.by_start["0x230019bc"]
        self.assertEqual(worker["label"], "normal source consumer entry")
        self.assertEqual(worker["span_bytes"], 516)
        self.assertEqual(worker["instruction_count"], 184)
        self.assertEqual(len(worker["jump_tables"]), 1)
        self.assertEqual(
            worker["visits_other_catalogue_entries"],
            [{"address": "0x23001a0c", "alias": "first_ring_service"}],
        )
        rate = self.by_start["0x230029ac"]
        self.assertEqual(rate["span_bytes"], 480)
        self.assertEqual(rate["instruction_count"], 190)
        self.assertEqual(len(rate["jump_tables"]), 1)
        # These two receiver entries are the only previously-no-span spans with
        # these exact sizes in the frozen input.
        self.assertEqual(self.by_start["0x23001ce2"]["span_bytes"], 122)
        self.assertEqual(self.by_start["0x23001d5c"]["span_bytes"], 320)

    def test_receiver_ram_veneers_target_real_functions(self):
        for address, target in (
            ("0x23003960", "0xe0bb67c"),
            ("0x23003970", "0xe0c27ea"),
        ):
            row = self.by_start[address]
            self.assertEqual(row["span_bytes"], 8)
            self.assertEqual(row["mapping_kind"], "boot_copy")
            self.assertEqual(
                row["tail_targets"],
                [{"site": address, "target": target}],
            )
            self.assertEqual(row["literals"][0]["address"], hex(int(address, 16) + 4))

    def test_only_expected_entries_need_extended_search(self):
        extended = {
            row["start"]
            for row in self.rows
            if row["extended_region_search"]
        }
        self.assertEqual(
            extended,
            {"0xe071fe8", "0xe07f190", "0xe07f212", "0x230019bc"},
        )

    def test_three_entries_execute_shared_entry_code(self):
        shared = {
            row["start"]
            for row in self.rows
            if row["visits_other_catalogue_entries"]
        }
        self.assertEqual(
            shared,
            {"0xe07f190", "0xe07f212", "0x230019bc"},
        )

    def test_v5_span_exceptions_are_exactly_the_audited_seven(self):
        audit = self.summary["v5_span_audit"]
        self.assertEqual(len(audit), 7)
        self.assertEqual(
            {row["entry"] for row in audit},
            {
                "0xe0728c4",
                "0xe0824a6",
                "0xe0824ec",
                "0xe082718",
                "0xe08289e",
                "0xe085e8c",
                "0x23004ea8",
            },
        )
        for row in audit:
            self.assertGreater(row["excess_bytes"], 0)
            self.assertEqual(row["image_role"], "mouse_cpurad")

    def test_union_sizes_and_no_cross_image_merging(self):
        self.assertEqual(
            self.summary["counts"][
                "sum_recovered_footprint_bytes_across_images"
            ],
            35980,
        )
        self.assertEqual(
            self.summary["roles"]["mouse_cpurad"][
                "union_recovered_footprint_bytes"
            ],
            30274,
        )
        self.assertEqual(
            self.summary["roles"]["receiver_cpurad"][
                "union_recovered_footprint_bytes"
            ],
            5706,
        )
        self.assertEqual(
            self.summary["roles"]["mouse_cpurad"][
                "union_v5_selected_intervals_mapped_bytes"
            ],
            13102,
        )

    def test_rate_divisor_table_shape(self):
        row = self.by_start["0xe0b2b78"]
        self.assertEqual(row["span_bytes"], 80)
        self.assertEqual(row["instruction_count"], 32)
        self.assertEqual(len(row["jump_tables"]), 1)
        table = row["jump_tables"][0]
        self.assertEqual(table["bound"], 7)
        self.assertEqual(len(table["cases"]), 8)
        self.assertEqual(
            table["cases"][0]["target"], "0xe0b2b9c"
        )
        self.assertEqual(
            table["cases"][7]["target"], "0xe0b2bb4"
        )

    def test_mouse_previously_no_span_entries(self):
        expected = {
            "0xe070c70": 3512,
            "0xe071fe8": 1204,
            "0xe082086": 144,
            "0xe08271e": 12,
            "0xe082a30": 82,
            "0xe082c8a": 82,
            "0xe0832aa": 550,
        }
        actual = {
            row["start"]: row["span_bytes"]
            for row in self.rows
            if row["image_role"] == "mouse_cpurad"
            and row["catalogue_scope_type"]
            == "localized_entry_without_span"
        }
        self.assertEqual(actual, expected)

    def test_supplemental_helper_candidates_are_separate_and_closed(self):
        path = HERE / "evidence" / "helper-candidates.json"
        self.assertTrue(path.is_file())
        catalogue = json.loads(path.read_text("utf-8"))
        self.assertEqual(catalogue["counts"]["helper_candidates"], 268)
        self.assertEqual(catalogue["counts"]["cfg_closed"], 268)
        self.assertEqual(
            catalogue["counts"]["by_role"],
            {"mouse_cpurad": 205, "receiver_cpurad": 63},
        )
        self.assertEqual(catalogue["counts"]["instructions"], 6999)
        for role in ("mouse_cpurad", "receiver_cpurad"):
            for helper in catalogue["roles"][role]["helpers"]:
                self.assertTrue(helper["control_flow_complete"])
                self.assertEqual(helper["unresolved"], [])
                self.assertTrue(helper["callers"])
        mouse = {
            helper["start"]: helper
            for helper in catalogue["roles"]["mouse_cpurad"]["helpers"]
        }
        receiver = {
            helper["start"]: helper
            for helper in catalogue["roles"]["receiver_cpurad"]["helpers"]
        }
        self.assertEqual(mouse["0xe087d88"]["span_bytes"], 14)
        self.assertEqual(mouse["0xe0682f0"]["span_bytes"], 668)
        self.assertEqual(receiver["0xe0be7f0"]["span_bytes"], 10)
        self.assertEqual(receiver["0xe0bc028"]["span_bytes"], 36)


if __name__ == "__main__":
    unittest.main(verbosity=2)
