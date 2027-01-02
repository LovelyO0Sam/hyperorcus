#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Offline assertions over the generated Kunai evidence."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"


def load(name: str) -> dict:
    return json.loads((EVIDENCE / name).read_text(encoding="utf-8"))


class KunaiLabTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.inventory = load("firmware_inventory.json")
        cls.host = load("host_surface.json")
        cls.files = cls.inventory["files"]
        cls.by_path = {record["path"]: record for record in cls.files}

    def test_source_snapshot_hashes(self) -> None:
        for info in self.inventory["source_hashes"].values():
            self.assertTrue(info["matches_expected_snapshot"])
        self.assertTrue(self.host["source"]["matches_expected_snapshot"])
        self.assertEqual(self.host["source"]["product_version_meta"]["value"], "3.0.0")
        self.assertEqual(self.host["source"]["build_id_meta"]["value"], "0bfa2ee55c28")

    def test_catalog_counts_and_no_hash_mismatch(self) -> None:
        inv = self.inventory
        self.assertEqual(inv["manifest_rows"], 5)
        self.assertEqual(inv["host_release_rows"], 5)
        self.assertTrue(inv["embedded_release_table_equals_releases_json"])
        self.assertEqual(inv["expected_physical_bin_paths"], 35)
        self.assertEqual(inv["physical_bin_files"], 35)
        self.assertEqual(inv["unique_bin_content_hashes"], 32)
        self.assertEqual(inv["missing_on_disk"], [])
        self.assertEqual(inv["unexpected_on_disk"], [])
        self.assertEqual(inv["hash_or_size_mismatches"], [])
        self.assertEqual(len(inv["duplicate_content_groups"]), 2)
        for record in self.files:
            self.assertTrue(record["size_matches_publisher_table"], record["path"])
            self.assertTrue(record["sha256_matches_publisher_table"], record["path"])

    def test_version_rows_and_routes(self) -> None:
        rows = {(r["version"], r["channel"], r["route"]) for r in self.inventory["rows"]}
        self.assertEqual(rows, {
            ("96.86", "release", "kunai"),
            ("97.47", "tester", "compx"),
            ("97.48", "tester", "compx"),
            ("97.49", "tester", "compx"),
            ("97.49", "release", "signed3"),
        })
        self.assertEqual(self.inventory["format_counts"], {
            "compx_chip_49byte_reports": 8,
            "compx_comusb_nordic": 8,
            "kup3_signed3_manifest_body": 19,
        })
        self.assertEqual(self.inventory["comusb_target_name_counts"], {
            "NRF54L05_8K": 4,
            "NRF54L15_8K": 4,
        })

    def test_comusb_headers_are_plaintext_but_payloads_are_opaque(self) -> None:
        nordic = [r for r in self.files if r["format"] == "compx_comusb_nordic"]
        self.assertEqual(len(nordic), 8)
        for record in nordic:
            detail = record["detail"]
            self.assertTrue(detail["header_checksum_ok"], record["path"])
            self.assertTrue(detail["padding_2d0_to_2000_all_zero"], record["path"])
            self.assertTrue(detail["b0_template_valid"], record["path"])
            self.assertTrue(detail["single_component"], record["path"])
            self.assertEqual(detail["comusb_magic"], "ComUsbUpgradeFile")
            expected_target = "NRF54L15_8K" if "mouse" in record["path"] else "NRF54L05_8K"
            self.assertEqual(detail["target_name"], expected_target)
            self.assertEqual(detail["firmware_length"] + 0x2000, record["size"])
            self.assertEqual(
                (detail["b0_install_length_be32"] + 15) & ~15,
                detail["firmware_length"])
        for record in self.files:
            surface = record["payload_surface"]
            self.assertGreater(surface["entropy_bits_per_byte"], 7.98, record["path"])
            self.assertEqual(surface["length_mod_16"], 0, record["path"])
            self.assertEqual(surface["plausible_arm_vector_tables"], 0, record["path"])
            self.assertLessEqual(surface["readable_ascii_strings_ge8"], 2, record["path"])

    def test_signed_manifests_parsed_without_signature_verification(self) -> None:
        signed = [r for r in self.files if r["format"] == "kup3_signed3_manifest_body"]
        self.assertEqual(len(signed), 19)
        for record in signed:
            manifest = record["detail"]["manifest"]
            self.assertEqual(manifest["magic"], "KUNAIUP3")
            self.assertTrue(manifest["manifest_structural_form_ok"], record["path"])
            self.assertTrue(manifest["file_bytes_match_public_formula"], record["path"])
            self.assertFalse(manifest["signature_verified_by_this_script"], record["path"])
            self.assertFalse(record["detail"]["trailer"]["length"] < 0, record["path"])

    def test_recovery_files_are_update_images_not_runtime_recovery(self) -> None:
        recovery = [r for r in self.files if r["is_recovery_file"]]
        self.assertEqual(len(recovery), 15)
        self.assertTrue(all(r["path"].endswith(".bin") for r in recovery))
        self.assertTrue(all(r["detail"]["manifest"]["role_byte"] == 1 for r in recovery))
        self.assertEqual(sorted(r["detail"]["manifest"]["sequence"] for r in recovery),
                         [15, 16, 17, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30])
        self.assertIn("recovery loader", " ".join(
            row["text"] for row in self.host["update_recovery_files"]["comment"]))
        self.assertIn("not a", self.host["update_recovery_files"]["meaning_confirmed_by_host"])

    def test_host_sends_stored_bytes_unchanged(self) -> None:
        route = self.host["update_route"]
        self.assertIn("sends stored bytes as they are", route["header_comment"]["text"])
        self.assertIn("loaders hold the transport key", route["header_comment"]["text"])
        self.assertIn("pkg.subarray(0x2000 + off", route["nordic_b1_copy"]["text"])
        self.assertIn("file.subarray(256 + off", route["signed_body_upload"]["text"])
        self.assertFalse(route["host_decodes_update_body"])
        self.assertEqual(
            self.inventory["scope_and_protection"]["signature_verified_by_this_script"], False)
        self.assertEqual(
            self.inventory["scope_and_protection"]["decryption_attempted"], False)

    def test_sensorlock_public_mentions_are_release_notes_only(self) -> None:
        self.assertIn("Major SensorLock improvements.",
                      [item["en"] for row in self.host["firmware_news"] if row["version"] == "97.47"
                       for item in row["items"]])
        news_9749 = [item["en"] for row in self.host["firmware_news"]
                     if row["version"] == "97.49" for item in row["items"]]
        self.assertTrue(any("72 µs from sensor to USB" in item for item in news_9749))
        self.assertTrue(any("Tracking resumes sooner when the mouse wakes up." == item
                            for item in news_9749))
        self.assertEqual(self.host["keyword_scan_case_insensitive"]["SensorLock"]["lines"], [11831])
        self.assertTrue(
            self.host["derived_observations"][
                "explicit_sensorlock_mentions_only_in_release_news"])
        self.assertFalse(
            self.host["derived_observations"]["host_has_public_sensorlock_setting_or_control"])

    def test_exposure_telemetry_is_not_per_frame_feedback(self) -> None:
        view = self.host["sensor_view"]
        self.assertIn("exposure: reply[9] | reply[10] << 8",
                      view["legacy_status_exposure_decode"]["text"])
        self.assertIn("exposure: payload[5] | payload[6] << 8",
                      view["ksc3_status_exposure_decode"]["text"])
        aggregation = " ".join(
            " ".join(row["text"].replace("*", " ").split())
            for row in view["aggregation_comment"])
        self.assertIn("Status holds the figures since the one before", aggregation)
        self.assertIn("once a millisecond", aggregation)
        self.assertEqual(view["observed_public_exposure_fields"],
                         ["detailLow", "detail", "detailHigh", "exposure", "lifted", "moved"])
        self.assertFalse(view["frame_id_or_timestamp_in_status_fields"])
        self.assertFalse(view["is_control_loop_feedback"])
        self.assertEqual(self.host["derived_observations"][
            "host_has_public_runtime_stop_frame_recovery"], False)

    def test_fast_shutter_is_exposure_length_not_sensorlock(self) -> None:
        view = self.host["sensor_view"]
        self.assertIn("Shorter exposure on each frame", view["fast_shutter_hint_en"]["text"])
        self.assertIn("shorter exposure on each frame", view["fast_shutter_hint_en"]["text"].lower())
        self.assertIn("缩短每帧的曝光时间", view["fast_shutter_hint_zh"]["text"])
        self.assertIn("FastShutterField = 32", view["fast_shutter_field"]["text"])
        self.assertEqual(self.host["keyword_scan_case_insensitive"][
            "exposure feedback"]["occurrences"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
