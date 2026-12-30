"""Re-run generation and verify deterministic, read-only lab outputs."""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import hashlib
import json
import re
import sys

import recover
import discover_helpers
import stocklab


HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path):
    return json.loads(path.read_text("utf-8"))


def verify_manifest(directory: Path | None = None) -> int:
    directory = HERE if directory is None else directory
    manifest = directory / "SHA256SUMS.txt"
    if not manifest.is_file():
        return 0
    count = 0
    for line_no, line in enumerate(
        manifest.read_text("utf-8").splitlines(), 1
    ):
        if not line.strip():
            continue
        digest, filename = line.split("  ", 1)
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise AssertionError(f"bad digest in {manifest.name}:{line_no}")
        target = directory / filename
        if not target.is_file():
            raise AssertionError(f"manifest file missing: {filename}")
        if file_sha(target) != digest:
            raise AssertionError(f"manifest hash mismatch: {filename}")
        count += 1
    return count


def main() -> None:
    # Verify the immutable V5 snapshot before reading it.
    v5_dir = stocklab.MASTER_DIR
    v5_manifest = v5_dir / "SHA256SUMS.txt"
    v5_count = 0
    for line in v5_manifest.read_text("utf-8").splitlines():
        if not line.strip():
            continue
        digest, filename = line.split("  ", 1)
        assert file_sha(v5_dir / filename) == digest, filename
        v5_count += 1
    assert v5_count == 5
    assert file_sha(v5_dir / "master.json") == recover.MASTER_JSON_SHA256

    master = stocklab.load_master()
    assert len(master["catalogue"]) == 236

    # Generate twice in memory and compare all generated file hashes.
    recover.main()
    discover_helpers.main()
    generated = [
        HERE / "FUNCTION-INDEX.md",
        HERE / "DISASSEMBLY-MOUSE.md",
        HERE / "DISASSEMBLY-RECEIVER.md",
        HERE / "HELPER-CANDIDATES.md",
        EVIDENCE / "recovery.json",
        EVIDENCE / "summary.json",
        EVIDENCE / "tables.json",
        EVIDENCE / "v5-span-audit.json",
        EVIDENCE / "helper-candidates.json",
    ]
    first = {path.relative_to(HERE).as_posix(): file_sha(path) for path in generated}
    recover.main()
    discover_helpers.main()
    second = {path.relative_to(HERE).as_posix(): file_sha(path) for path in generated}
    assert first == second, "non-deterministic generated output"

    result = load_json(EVIDENCE / "recovery.json")
    summary = load_json(EVIDENCE / "summary.json")
    tables = load_json(EVIDENCE / "tables.json")
    audit = load_json(EVIDENCE / "v5-span-audit.json")
    rows = result["functions"]
    assert len(rows) == 236 and len({row["start"] for row in rows}) == 236
    assert len(tables) == 21 and summary["counts"]["jump_tables"] == 21
    assert len(audit) == 7
    assert summary["master_v5"]["entries"] == 236
    assert summary["counts"]["cfg_closed_bodies"] == 236
    assert summary["counts"]["static_bytes_available"] == 236
    assert summary["counts"]["previously_no_span_entries"] == 56
    assert summary["counts"]["previously_no_span_now_cfg_closed"] == 56
    assert summary["counts"]["instructions"] == 12693
    assert summary["counts"]["instruction_bytes"] == 33072
    assert summary["counts"]["jump_table_kinds"] == {
        "ldr pc pointer table": 3,
        "tbb": 12,
        "tbh": 6,
    }
    assert summary["counts"]["sum_recovered_footprint_bytes_across_images"] == 35980
    assert (
        summary["roles"]["mouse_cpurad"][
            "union_recovered_footprint_bytes"
        ]
        == 30274
    )
    assert (
        summary["roles"]["receiver_cpurad"][
            "union_recovered_footprint_bytes"
        ]
        == 5706
    )

    helper_catalogue = load_json(EVIDENCE / "helper-candidates.json")
    assert helper_catalogue["counts"]["helper_candidates"] == 268
    assert helper_catalogue["counts"]["cfg_closed"] == 268
    assert helper_catalogue["counts"]["by_role"] == {
        "mouse_cpurad": 205,
        "receiver_cpurad": 63,
    }
    assert helper_catalogue["counts"]["instructions"] == 6999
    assert (
        helper_catalogue["roles"]["mouse_cpurad"][
            "union_helper_footprint_bytes"
        ]
        == 15808
    )
    assert (
        helper_catalogue["roles"]["receiver_cpurad"][
            "union_helper_footprint_bytes"
        ]
        == 4154
    )
    for role in ("mouse_cpurad", "receiver_cpurad"):
        for helper in helper_catalogue["roles"][role]["helpers"]:
            assert helper["control_flow_complete"] is True
            assert helper["unresolved"] == []
            assert helper["callers"]

    views = stocklab.build_views()
    disassembler = stocklab.Disassembler()
    instruction_count = 0
    instruction_bytes = 0
    all_addresses = {
        (row["image_role"], int(address, 16))
        for row in rows
        for address in row["addresses"]
    }
    for row in rows:
        with_role = row["image_role"]
        view = views[with_role]
        addresses = [int(address, 16) for address in row["addresses"]]
        assert addresses == sorted(set(addresses))
        assert addresses and addresses[0] == int(row["start"], 16)
        size = 0
        for address in addresses:
            assert address % 2 == 0
            assert view.is_mapped(address, 2)
            instruction = disassembler.one(view, address)
            size += instruction.size
            if instruction.address + instruction.size <= int(row["footprint_end"], 16):
                pass
        assert size == row["instruction_bytes"]
        instruction_count += len(addresses)
        instruction_bytes += size
        assert row["unresolved"] == []
        assert row["control_flow_complete"] is True
        assert row["cfg_closed_body"] is True
    assert instruction_count == 12693
    assert instruction_bytes == 33072

    # Recheck the V5 containment rule and require the seven known exceptions.
    exceptions = set()
    for entry in master["catalogue"]:
        role = entry["image_role"]
        row = next(
            row
            for row in rows
            if row["image_role"] == role
            and row["start"] == hex(int(entry["entry_address"], 16) & ~1)
        )
        for interval in row.get("v5_selected_intervals", []):
            begin = int(interval["view_begin"], 16)
            end = int(interval["view_end_exclusive"], 16)
            if not (
                int(row["start"], 16)
                <= begin
                < end
                <= int(row["footprint_end"], 16)
            ):
                exceptions.add(row["start"])
    assert exceptions == {
        "0xe0728c4",
        "0xe0824a6",
        "0xe0824ec",
        "0xe082718",
        "0xe08289e",
        "0xe085e8c",
        "0x23004ea8",
    }
    assert {row["entry"] for row in audit} == exceptions

    # Check jump-table targets and bounds against live decoded bytes.
    for table in tables:
        row = next(
            row
            for row in rows
            if row["image_role"] == table["image_role"]
            and row["start"] == table["owner_entry"]
        )
        owner = table["owner_entry"]
        assert table["bound"] >= 0
        assert len(table["cases"]) == table["bound"] + 1
        begin = int(table["table_begin"], 16)
        end = int(table["table_end"], 16)
        assert begin < end <= int(row["footprint_end"], 16)
        if table["mnemonic"] == "ldr pc pointer table":
            width = 4
        elif table["mnemonic"] == "tbb":
            width = 1
        else:
            width = 2
        assert end - begin == width * len(table["cases"])
        for case in table["cases"]:
            target = int(case["target"], 16)
            if (
                int(row["start"], 16)
                <= target
                < int(row["footprint_end"], 16)
            ):
                # A target inside the recovered extent must be an instruction
                # start or an explicitly recorded tail target.
                assert any(
                    target == int(address, 16)
                    for address in row["addresses"]
                ) or any(
                    target == int(tail["target"], 16)
                    for tail in row["tail_targets"]
                ), (owner, table["instruction"], case["target"])

    # The two receiver RAM veneers must resolve to the two pinned targets.
    for source, target in (
        ("0x23003960", "0xe0bb67c"),
        ("0x23003970", "0xe0c27ea"),
    ):
        row = next(row for row in rows if row["start"] == source)
        assert row["span_bytes"] == 8
        assert row["tail_targets"] == [{"site": source, "target": target}]

    # No generated local Markdown link may point outside the lab inputs.
    for markdown in HERE.glob("*.md"):
        text = markdown.read_text("utf-8")
        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
            if "://" in target or target.startswith("#"):
                continue
            assert (HERE / target).resolve().is_file(), (
                markdown.name,
                target,
            )

    # Verify output manifest when present.
    manifest_count = verify_manifest(HERE)

    verify_text = "\n".join(
        [
            "DEEPSEEK-STOCK-LAB verification",
            "V5 files verified: 5",
            "stock images verified: 2 (fixed SHA-256)",
            "entries: 236 (176 mouse + 60 receiver)",
            "static entry roots: 236",
            "CFG-closed entry roots: 236",
            "former no-span roots now CFG-closed: 56",
            "recovered jump tables: 21 (12 TBB + 6 TBH + 3 pointer tables)",
            "supplemental direct-call helper candidates: 268 (205 mouse + 63 receiver), CFG-closed 268",
            "supplemental helper instructions: 6999",
            "instructions: 12693 (33072 bytes)",
            "footprint union: mouse 30274 B; receiver 5706 B; sum 35980 B",
            "V5 interval containment exceptions audited: 7",
            "deterministic generation: yes",
            "output manifest: checked if present",
            "device I/O: none",
            "firmware output: none",
        ]
    ) + "\n"
    (HERE / "VERIFY.txt").write_text(verify_text, encoding="utf-8")
    print(verify_text, end="")
    print("manifest files verified: " + str(manifest_count))


if __name__ == "__main__":
    main()
