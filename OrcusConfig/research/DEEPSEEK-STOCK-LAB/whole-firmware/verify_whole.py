"""Verify the whole-image Ghidra decompilation deliverables."""
from __future__ import annotations

from pathlib import Path
import csv
import hashlib
import json
import re
import sys

import summarize


HERE = Path(__file__).resolve().parent
ORCUS = HERE.parents[2]
INPUTS = HERE / "inputs"
OUT = HERE / "ghidra-output"
EVIDENCE = HERE / "evidence"

sys.path.insert(0, str(ORCUS / "bin" / "source"))
from superlamzu.hexfile import Image  # noqa: E402

from build_seeds import IMAGES  # noqa: E402


EXPECTED_ROLE = {
    "mouse_cpurad": {
        "functions": 1663,
        "instructions": 67388,
        "instruction_bytes": 172770,
        "outside": 0,
    },
    "receiver_cpuapp": {
        "functions": 442,
        "instructions": 11957,
        "instruction_bytes": 31442,
        "outside": 0,
    },
    "receiver_cpurad": {
        "functions": 1126,
        "instructions": 31950,
        "instruction_bytes": 82794,
        "outside": 10,
    },
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path):
    return json.loads(path.read_text("utf-8"))


def verify_manifest() -> int:
    manifest = HERE / "SHA256SUMS.txt"
    if not manifest.is_file():
        return 0
    count = 0
    for line in manifest.read_text("utf-8").splitlines():
        if not line.strip():
            continue
        digest, filename = line.split("  ", 1)
        assert re.fullmatch(r"[0-9a-f]{64}", digest)
        target = HERE / filename
        assert target.is_file(), filename
        assert sha256(target) == digest, filename
        count += 1
    return count


def main() -> None:
    # Verify pinned source HEX files and raw conversions.
    for role, facts in IMAGES.items():
        assert sha256(facts["hex"]) == facts["sha256"], role
        image = Image(facts["hex"])
        assert (INPUTS / f"{role}.bin").read_bytes() == image.data, role

    # Regenerate deterministic aggregate files.
    summarize.main()
    summary = load_json(EVIDENCE / "whole-summary.json")
    assert summary["totals"]["functions"] == 3231
    assert summary["totals"]["decompiled_functions"] == 3231
    assert summary["totals"]["decompiled_c_files"] == 3231
    assert summary["totals"]["instructions"] == 111295
    assert summary["totals"]["instruction_bytes"] == 287006
    assert summary["totals"]["unresolved_code_references"] == 0
    assert summary["totals"]["unassigned_instruction_clusters"] == 1
    assert summary["known_entry_coverage"] == {
        "v5_entries": 236,
        "v5_entries_covered_as_function_starts": 236,
        "helper_candidates": 268,
        "helper_candidates_covered_as_function_starts": 268,
    }

    for role, expected in EXPECTED_ROLE.items():
        value = summary["images"][role]
        for key, expected_value in expected.items():
            actual = value[
                "instruction_bytes_outside_functions" if key == "outside" else key
            ]
            assert actual == expected_value, (role, key, actual, expected_value)
        assert value["decompiled_functions"] == value["functions"]
        assert value["decompiled_c_files"] == value["functions"]
        tsv_rows = list(
            csv.DictReader(
                (OUT / role / "functions.tsv").open(encoding="utf-8"),
                delimiter="\t",
            )
        )
        assert len(tsv_rows) == value["functions"]
        assert all(row["decompile_ok"] == "true" for row in tsv_rows)
        expected_c = {Path(row["code_file"]).name for row in tsv_rows}
        actual_c = {path.name for path in (OUT / role / "functions").glob("*.c")}
        assert expected_c == actual_c, (role, len(expected_c ^ actual_c))
        for name in actual_c:
            assert (OUT / role / "functions" / name).stat().st_size > 0
        unresolved = list(
            csv.DictReader(
                (OUT / role / "unresolved-code-references.tsv").open(
                    encoding="utf-8"
                ),
                delimiter="\t",
            )
        )
        assert unresolved == []
        clusters = list(
            csv.DictReader(
                (OUT / role / "unassigned-clusters.tsv").open(encoding="utf-8"),
                delimiter="\t",
            )
        )
        if role == "receiver_cpurad":
            assert len(clusters) == 1
            assert clusters[0]["start"] == "0xe0c3200"
            assert clusters[0]["instructions"] == "5"
        else:
            assert clusters == []

    # Check the known-entry address sets directly against the final TSV sets,
    # not only via the summary counts.
    base = load_json(HERE.parent / "evidence/recovery.json")
    helpers = load_json(HERE.parent / "evidence/helper-candidates.json")
    for role in ("mouse_cpurad", "receiver_cpurad"):
        final_starts = {
            int(row["entry"], 16)
            for row in csv.DictReader(
                (OUT / role / "functions.tsv").open(encoding="utf-8"),
                delimiter="\t",
            )
        }
        v5_starts = {
            int(row["start"], 16)
            for row in base["functions"]
            if row["image_role"] == role
        }
        helper_starts = {
            int(row["start"], 16)
            for row in helpers["roles"][role]["helpers"]
        }
    assert v5_starts <= final_starts
    assert helper_starts <= final_starts

    # Verify the stock-input provenance audit. This does not re-extract the
    # factory archives; audit_input_provenance.py regenerates that evidence.
    provenance = load_json(EVIDENCE / "input-provenance.json")
    assert (
        sha256(ORCUS / provenance["target_manifest"]["path"])
        == provenance["target_manifest"]["sha256"]
    )
    assert provenance["target_manifest"]["registered_image_count"] == 3
    assert provenance["target_manifest"]["registered_mouse_image_count"] == 1
    assert provenance["target_manifest"]["registered_mouse_cpuapp_image_count"] == 0
    factory = provenance["factory_updater_summary"]
    assert factory == {
        "count": 2,
        "embedded_firmware_members": 3,
        "mouse_updater_firmware_members": 1,
        "receiver_updater_firmware_members": 2,
        "all_members_match_registered_stock": True,
        "mouse_cpuapp_member_found": False,
    }
    for updater in provenance["factory_updaters"]:
        assert sha256(ORCUS / updater["path"]) == updater["sha256"]
        assert updater["all_firmware_members_match_registered_stock"] is True
        assert updater["has_mouse_cpuapp_firmware_member"] is False
        for member in updater["firmware_members"]:
            assert member["matches_registered_stock_sha256"] is True
    hex_inventory = provenance["hex_inventory"]
    assert hex_inventory["total_hex_files"] == 53
    assert hex_inventory["unique_sha256_count"] == 40
    assert hex_inventory["registered_stock_input_count"] == 3
    assert hex_inventory["identical_copy_of_stock_count"] == 1
    assert hex_inventory["outside_registered_stock_hash_set_count"] == 49
    assert hex_inventory["explicitly_modified_build_orcus_super_count"] == 11
    assert provenance["zip_inventory"]["archive_count"] == 168
    assert provenance["zip_inventory"]["hex_or_bin_member_count"] == 4
    assert provenance["zip_inventory"]["cpuapp_named_member_count"] == 0
    assert provenance["zip_inventory"]["mouse_cpuapp_named_member_count"] == 0
    assert provenance["exe_inventory"]["exe_count"] == 1401
    assert provenance["exe_inventory"]["mouse_cpuapp_filename_marker_hits"] == 0
    marker_hits = provenance["exe_inventory"]["firmware_filename_marker_hits"]
    assert marker_hits["mouse_cpurad"]["count"] == 426
    assert marker_hits["receiver_cpuapp"]["count"] == 206
    assert marker_hits["receiver_cpurad"]["count"] == 284
    assert marker_hits["mouse_cpuapp"]["count"] == 0

    assert (HERE / "WHOLE-FIRMWARE-REPORT.md").is_file()
    assert (HERE / "FUNCTION-INDEX.md").is_file()
    assert (HERE / "ALL-FUNCTIONS.tsv").is_file()
    assert (HERE / "inputs/mouse_cpurad.bin").is_file()

    verify_text = "\n".join(
        [
            "ORCUS whole-readable-firmware verification",
            "fixed source HEX images verified: 3",
            "raw inputs match HEX payloads: 3/3",
            "Ghidra functions: 3231",
            "decompiled C files: 3231",
            "instructions: 111295",
            "instruction bytes: 287006",
            "unresolved code references: 0",
            "unassigned instruction clusters: 1 (receiver_cpurad 0xe0c3200, 5 data-like instructions, 10 bytes)",
            "V5 entries as final function starts: 236/236",
            "first-round helper candidates as final function starts: 268/268",
            "input provenance: 2 factory installers / 3 embedded HEX verified; 53 HEX, 168 ZIP, 1401 EXE audited",
            "factory mouse installer embedded firmware: 1 CPURAD, 0 mouse CPUAPP",
            "mouse CPUAPP readable stock input present: no",
            "manifest verification: checked if present",
        ]
    ) + "\n"
    (HERE / "VERIFY.txt").write_text(verify_text, encoding="utf-8")
    print(verify_text, end="")
    print("manifest files verified: " + str(verify_manifest()))


if __name__ == "__main__":
    main()
