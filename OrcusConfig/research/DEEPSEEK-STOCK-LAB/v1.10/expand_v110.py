"""Expand 1.10 entry seeds from pointers, copy counterparts, and prologue audits."""
from __future__ import annotations

from pathlib import Path
import argparse
import csv
import json
import struct

from capstone import CS_ARCH_ARM, CS_MODE_THUMB, Cs


HERE = Path(__file__).resolve().parent
ROLES = {
    "mouse_cpurad": {
        "base": 0x0E067000,
        "end": 0x0E091F94,
        "copies": ((0x0E08A660, 0x23001C58, 0x4D88), (0x0E08F3E8, 0x230069E0, 0x2B98)),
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

# Filled only after reviewing uncovered-prologue candidates and confirmed
# control-flow gaps in the 1.10 images. No 0.0.1.9 address is copied here.
MANUAL_CODE_TARGETS = {
    "mouse_cpurad": {
        0x0E06779C: "manual_uncovered_leaf",
        0x0E0677C0: "manual_uncovered_function",
        0x0E067840: "manual_uncovered_function",
        0x0E067A4C: "manual_uncovered_function",
        0x0E067B70: "manual_uncovered_function",
        0x0E067BAC: "manual_uncovered_function",
        0x0E067C24: "manual_uncovered_function",
        0x0E067D3C: "manual_uncovered_function",
        0x0E067F18: "manual_uncovered_function",
        0x0E067FB8: "manual_uncovered_function",
        0x0E068046: "manual_uncovered_function",
        0x0E068098: "manual_uncovered_function",
        0x0E06DBD8: "manual_uncovered_function",
        0x0E06DC58: "manual_uncovered_function",
        0x0E06E1BC: "manual_uncovered_function",
        0x0E06E32C: "manual_uncovered_function",
        0x0E06E4B4: "manual_uncovered_function",
        0x0E06E584: "manual_uncovered_function",
        0x0E07EBE8: "manual_uncovered_function",
        0x0E07EC04: "manual_uncovered_function",
        0x0E07ECB4: "manual_uncovered_function",
        0x0E07EF18: "manual_uncovered_function",
        0x0E07EFF4: "manual_uncovered_function",
        0x0E087DAA: "manual_uncovered_function_with_movs_prefix",
        0x0E087DD6: "manual_uncovered_function_with_movs_prefix",
        0x0E06D4DC: "manual_uncovered_leaf",
        0x0E0895F0: "manual_uncovered_leaf",
        0x0E08AC58: "manual_uncovered_function",
        0x0E08B726: "manual_uncovered_function",
        0x0E08BA64: "manual_uncovered_function",
    },
    "receiver_cpuapp": {},
    "receiver_cpurad": {},
}


def merge_ranges(ranges: list[tuple[int, int]]) -> list[tuple[int, int]]:
    merged = []
    for begin, end in sorted(ranges):
        if merged and begin <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((begin, end))
    return merged


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-write", action="store_true")
    ap.add_argument(
        "--roles",
        nargs="+",
        choices=sorted(ROLES),
        default=sorted(ROLES),
        help="restrict expansion to selected roles",
    )
    args = ap.parse_args()

    inputs = HERE / "inputs"
    seed_dir = HERE / "seeds"
    out_root = HERE / "ghidra-output"
    report = {}
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    for role in args.roles:
        facts = ROLES[role]
        seed_path = seed_dir / f"{role}.seeds.csv"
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
        ranges = merge_ranges(ranges)

        def in_function(address: int) -> bool:
            return any(begin <= address < end for begin, end in ranges)

        intervals = [(facts["base"], facts["end"])]
        intervals += [(destination, destination + size) for _, destination, size in facts["copies"]]
        raw = (inputs / f"{role}.bin").read_bytes()

        # Thumb function pointers stored in literal pools and pointer tables.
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

        # Only direct CALL targets are unambiguous function starts. Jump
        # targets are often switch cases or intra-function labels.
        audit_path = out_root / role / "unresolved-code-references.tsv"
        call_added = []
        if audit_path.is_file():
            for row in csv.DictReader(audit_path.open(encoding="utf-8"), delimiter="\t"):
                if row["type"] != "UNCONDITIONAL_CALL":
                    continue
                target = int(row["to"], 16)
                if target not in existing and not in_function(target):
                    existing[target] = "unresolved_direct_call"
                    call_added.append((target, int(row["from"], 16)))

        manual_added = []
        for target, reason in sorted(MANUAL_CODE_TARGETS.get(role, {}).items()):
            if target not in existing:
                existing[target] = reason
                manual_added.append(target)

        # Seed both the flash original and the RAM runtime copy of every
        # currently observed function once a boot-copy pair is established.
        counterpart_added = []
        if tsv_path.is_file() and facts["copies"]:
            for row in csv.DictReader(tsv_path.open(encoding="utf-8"), delimiter="\t"):
                entry = int(row["entry"], 16)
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

        # A covered RAM function may have an uncovered prologue in its flash
        # source region. Add the source only when the RAM counterpart is
        # already a function and the source bytes look like a Thumb prologue.
        copy_source_added = []
        if tsv_path.is_file() and facts["copies"]:
            for offset in range(0, len(raw) - 3, 2):
                source_address = facts["base"] + offset
                if in_function(source_address):
                    continue
                h0, h1 = struct.unpack_from("<HH", raw, offset)
                is_prologue = (h0 & 0xFF00) == 0xB500 or (
                    h0 == 0xE92D and (h1 & 0x4000)
                )
                if not is_prologue:
                    continue
                for source, destination, size in facts["copies"]:
                    if source <= source_address < source + size:
                        target = destination + (source_address - source)
                        if in_function(target) and source_address not in existing:
                            existing[source_address] = "copy_source_covered_prologue"
                            copy_source_added.append((source_address, target))
                        break

        if not args.no_write:
            lines = ["# address,reason"]
            for address in sorted(existing):
                lines.append(f"0x{address:08x},{existing[address]}")
            seed_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

        # Report uncovered push/push.w-LR candidates for manual validation.
        candidates = []
        for offset in range(0, len(raw) - 3, 2):
            address = facts["base"] + offset
            if in_function(address) or address in existing:
                continue
            h0, h1 = struct.unpack_from("<HH", raw, offset)
            is_prologue = (h0 & 0xFF00) == 0xB500 or (
                h0 == 0xE92D and (h1 & 0x4000)
            )
            if not is_prologue:
                continue
            # Decode a short prefix to help distinguish genuine functions from
            # jump tables or literal data.
            instructions = []
            try:
                for ins in md.disasm(raw[offset : offset + 64], address):
                    instructions.append(f"{ins.mnemonic} {ins.op_str}".strip())
                    if ins.mnemonic in ("pop", "bx", "b") and len(instructions) >= 2:
                        # Keep going only for short forward branch decoding.
                        if ins.mnemonic == "pop" and "pc" in ins.op_str:
                            break
                        if ins.mnemonic == "bx" and "lr" in ins.op_str:
                            break
            except Exception:
                pass
            candidates.append(
                {
                    "address": address,
                    "reason": "uncovered_prologue_candidate",
                    "decoded_prefix": " ; ".join(instructions[:8]),
                }
            )
        if not args.no_write:
            lines = ["# address | decoded_prefix"]
            for row in candidates:
                lines.append(f"{row['address']:08x} | {row['decoded_prefix']}")
            (seed_dir / f"{role}.uncovered-prologues.txt").write_text(
                "\n".join(lines) + "\n", encoding="utf-8"
            )

        report[role] = {
            "total_seeds": len(existing),
            "new_pointer_seeds": len(added),
            "new_unresolved_call_seeds": len(call_added),
            "new_manual_code_seeds": len(manual_added),
            "manual_code_seeds": [hex(x) for x in manual_added],
            "new_copy_counterpart_seeds": len(counterpart_added),
            "copy_counterpart_sample": [
                {"from": hex(a), "to": hex(b)} for a, b in counterpart_added[:10]
            ],
            "new_copy_source_prologue_seeds": len(copy_source_added),
            "copy_source_prologue_sample": [
                {"source": hex(a), "covered_destination": hex(b)}
                for a, b in copy_source_added[:10]
            ],
            "pointer_seed_sample": [
                {"target": hex(target), "refs": [hex(x) for x in refs[:3]]}
                for target, refs in added[:10]
            ],
            "call_seed_sample": [
                {"target": hex(target), "from": hex(source)}
                for target, source in call_added[:10]
            ],
            "uncovered_prologue_candidates": len(candidates),
        }
        print(role, report[role])
    (seed_dir / "expansion-report.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
