"""Expand Ghidra entry seeds from raw Thumb pointers and unresolved calls.

Reads the current function-body ranges, scans the raw images for odd Thumb
pointers into executable mapped intervals, and adds targets that are still
outside all functions to the cumulative seed CSV.  This is for whole-image
function discovery, beyond the frozen 236 ordinary-entry map.
"""
from __future__ import annotations

from pathlib import Path
import csv
import json
import struct


HERE = Path(__file__).resolve().parent
ROLES = {
    "mouse_cpurad": {
        "base": 0x0E067000,
        "end": 0x0E091EA4,
        "copies": ((0x0E08A570, 0x23001C58, 0x4D88), (0x0E08F2F8, 0x230069E0, 0x2B98)),
    },
    "receiver_cpuapp": {
        "base": 0x0E03A800,
        "end": 0x0E045044,
        "copies": (),
    },
    "receiver_cpurad": {
        "base": 0x0E0B1000,
        "end": 0x0E0C7D84,
        "copies": ((0x0E0C3ABC, 0x230017A0, 0x2240), (0x0E0C5CFC, 0x230039E0, 0x2080)),
    },
}

# Short code islands that are not reached by a direct BL or a raw odd pointer,
# but are visible as valid Thumb function starts after Ghidra's first passes.
# They were identified from the unassigned-instruction audit and are kept
# explicit so the discovery process is reproducible.
MANUAL_CODE_TARGETS = {
    "mouse_cpurad": {
        0x0E06779C: "unassigned_leaf_prologue",
        0x0E0677C0: "uncovered_prologue_function",
        0x0E067840: "uncovered_prologue_function",
        0x0E067A4C: "uncovered_prologue_function",
        0x0E067B70: "uncovered_prologue_function",
        0x0E067BAC: "uncovered_prologue_function",
        0x0E067C24: "uncovered_prologue_function",
        0x0E067D3C: "uncovered_prologue_function",
        0x0E067F18: "uncovered_prologue_function",
        0x0E067FB8: "uncovered_prologue_function",
        0x0E068046: "uncovered_prologue_function",
        0x0E068098: "uncovered_prologue_function",
        0x0E06DBB4: "uncovered_prologue_function",
        0x0E06E198: "uncovered_prologue_function",
        0x0E06E308: "uncovered_prologue_function",
        0x0E06E490: "uncovered_prologue_function",
        0x0E06E560: "uncovered_prologue_function",
        0x0E0791C4: "unassigned_function_prologue",
        0x0E07EBB0: "uncovered_prologue_function",
        0x0E07EBCC: "uncovered_prologue_function",
        0x0E07EC7C: "uncovered_prologue_function",
        0x0E087D6C: "uncovered_prologue_function",
        0x0E087D3E: "unassigned_computed_jump_target",
        0x0E08AB68: "copy_source_prologue",
        0x23002250: "copy_destination_function",
        0x0E08B636: "copy_source_prologue",
        0x23002D1E: "copy_destination_function",
        0x0E08B974: "copy_source_wide_push_prologue",
        0x2300305C: "copy_destination_function",
        0x0E089580: "unassigned_small_leaf",
    },
    "receiver_cpuapp": {
        0x0E03D50C: "unassigned_computed_jump_target",
        0x0E044490: "unassigned_small_leaf",
    },
    "receiver_cpurad": {
        0x0E0B1800: "uncovered_prologue_function",
        0x0E0B1854: "uncovered_prologue_function",
        0x0E0B1A80: "uncovered_prologue_function",
        0x0E0B1AEC: "uncovered_prologue_function",
        0x0E0B1BE6: "uncovered_prologue_function",
        0x0E0B1C14: "uncovered_prologue_function",
        0x0E0B1C8C: "uncovered_prologue_function",
        0x0E0B1D00: "uncovered_prologue_function",
        0x0E0B1D30: "uncovered_prologue_function",
        0x0E0B1E30: "uncovered_prologue_function",
        0x0E0B1E50: "uncovered_prologue_function",
        0x0E0B1E84: "uncovered_prologue_function",
        0x0E0B1ED4: "uncovered_prologue_function",
        0x0E0B1EF0: "uncovered_prologue_function",
        0x0E0B1F18: "uncovered_prologue_function",
        0x0E0B1F40: "uncovered_prologue_function",
        0x0E0B1F78: "uncovered_prologue_function",
        0x0E0B1F96: "uncovered_prologue_function",
        0x0E0B1FC0: "uncovered_prologue_function",
        0x0E0B2018: "uncovered_prologue_function",
        0x0E0C5B18: "copy_source_wide_push_prologue",
        0x230037FC: "copy_destination_function",
        0x0E0C4B08: "copy_source_function_prologue",
        0x0E0C4B38: "copy_source_leaf_without_push",
        0x0E0B179C: "unassigned_leaf_prologue",
        0x0E0C30A0: "unassigned_computed_jump_target",
        0x230047E8: "unassigned_branch_thunk",
    },
}


def main() -> None:
    inputs = HERE / "inputs"
    seeds = HERE / "seeds"
    out_root = HERE / "ghidra-output"
    report = {}
    for role, facts in ROLES.items():
        seed_path = seeds / f"{role}.seeds.csv"
        existing = {}
        for line in seed_path.read_text("utf-8").splitlines():
            if not line or line.startswith("#"):
                continue
            address, reason = line.split(",", 1)
            existing[int(address, 16)] = reason

        tsv_path = out_root / role / "functions.tsv"
        ranges = []
        if tsv_path.is_file():
            for row in csv.DictReader(tsv_path.open(encoding="utf-8"), delimiter="\t"):
                for part in row["body_ranges"].split(";"):
                    begin, end = part.split("-")
                    ranges.append((int(begin, 16), int(end, 16)))

        def in_function(address: int) -> bool:
            return any(begin <= address < end for begin, end in ranges)

        intervals = [(facts["base"], facts["end"])]
        intervals += [(destination, destination + size) for _, destination, size in facts["copies"]]

        raw = (inputs / f"{role}.bin").read_bytes()
        pointer_targets = {}
        for offset in range(0, len(raw) - 3, 4):
            value = struct.unpack_from("<I", raw, offset)[0]
            if not (value & 1):
                continue
            target = value & ~1
            if not any(begin <= target < end for begin, end in intervals):
                continue
            if in_function(target):
                continue
            pointer_targets.setdefault(target, []).append(facts["base"] + offset)

        added = []
        for target, refs in sorted(pointer_targets.items()):
            if target not in existing:
                existing[target] = "raw_thumb_pointer"
                added.append((target, refs))

        # Direct calls that still do not resolve to a function are unambiguous
        # entry candidates and easy to add as well.
        audit_path = out_root / role / "unresolved-code-references.tsv"
        call_added = []
        if audit_path.is_file():
            for row in csv.DictReader(audit_path.open(encoding="utf-8"), delimiter="\t"):
                if row["type"] != "UNCONDITIONAL_CALL":
                    continue
                target = int(row["to"], 16)
                if target not in existing:
                    existing[target] = "unresolved_direct_call"
                    call_added.append((target, int(row["from"], 16)))

        manual_added = []
        for target, reason in sorted(MANUAL_CODE_TARGETS.get(role, {}).items()):
            if target not in existing:
                existing[target] = reason
                manual_added.append(target)

        counterpart_added = []
        if tsv_path.is_file() and facts["copies"]:
            for entry_text in [
                row["entry"]
                for row in csv.DictReader(
                    tsv_path.open(encoding="utf-8"), delimiter="\t"
                )
            ]:
                entry = int(entry_text, 16)
                for source, destination, size in facts["copies"]:
                    counterpart = None
                    if destination <= entry < destination + size:
                        counterpart = source + (entry - destination)
                    elif source <= entry < source + size:
                        counterpart = destination + (entry - source)
                    if (
                        counterpart is not None
                        and counterpart not in existing
                        and not in_function(counterpart)
                    ):
                        existing[counterpart] = "copy_counterpart"
                        counterpart_added.append((entry, counterpart))

        source_prologue_added = []
        if tsv_path.is_file() and facts["copies"]:
            raw = (inputs / f"{role}.bin").read_bytes()
            base = facts["base"]
            for offset in range(0, len(raw) - 3, 2):
                address = base + offset
                if in_function(address):
                    continue
                h0, h1 = struct.unpack_from("<HH", raw, offset)
                is_push_lr = (h0 & 0xFF00) == 0xB500
                is_pushw_lr = h0 == 0xE92D and (h1 & 0x4000)
                if not (is_push_lr or is_pushw_lr):
                    continue
                for source, destination, size in facts["copies"]:
                    if source <= address < source + size:
                        counterpart = destination + (address - source)
                        if (
                            in_function(counterpart)
                            and address not in existing
                        ):
                            existing[address] = "copy_source_covered_prologue"
                            source_prologue_added.append((address, counterpart))
                        break

        lines = ["# address,reason"]
        for address in sorted(existing):
            lines.append(f"0x{address:08x},{existing[address]}")
        seed_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        report[role] = {
            "total_seeds": len(existing),
            "new_pointer_seeds": len(added),
            "new_unresolved_call_seeds": len(call_added),
            "new_manual_code_seeds": len(manual_added),
            "manual_code_seeds": [hex(x) for x in manual_added],
            "new_copy_counterpart_seeds": len(counterpart_added),
            "copy_counterpart_sample": [
                {"from": hex(a), "to": hex(b)}
                for a, b in counterpart_added[:10]
            ],
            "new_copy_source_prologue_seeds": len(source_prologue_added),
            "copy_source_prologue_sample": [
                {"source": hex(a), "covered_destination": hex(b)}
                for a, b in source_prologue_added[:10]
            ],
            "pointer_seed_sample": [
                {"target": hex(target), "refs": [hex(x) for x in refs[:3]]}
                for target, refs in added[:10]
            ],
            "call_seed_sample": [
                {"target": hex(target), "from": hex(source)}
                for target, source in call_added[:10]
            ],
        }
        print(role, report[role])
    (seeds / "expansion-report.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
