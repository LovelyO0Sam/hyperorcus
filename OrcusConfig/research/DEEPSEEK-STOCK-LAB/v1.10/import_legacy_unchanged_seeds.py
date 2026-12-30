"""Reuse verified 0.0.1.9 seeds for the unchanged 1.10 receiver code.

The 1.10 receiver CPUAPP image is byte-identical to 0.0.1.9. The 1.10 receiver
CPURAD image differs from 0.0.1.9 in exactly one data byte outside every
0.0.1.9 function body, so its function starts and boundaries are unchanged.
For these two roles the previously validated 0.0.1.9 seed set is therefore
valid input evidence for a fresh Ghidra analysis of the 1.10 binaries.
The mouse image changed materially and is never re-seeded from 0.0.1.9.
"""
from __future__ import annotations

from pathlib import Path
import csv
import hashlib
import json


HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "whole-firmware"
SEEDS = HERE / "seeds"
OUT = HERE / "ghidra-output"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    old_cpuapp = (OLD / "inputs/receiver_cpuapp.bin").read_bytes()
    old_cpurad = (OLD / "inputs/receiver_cpurad.bin").read_bytes()
    new_cpuapp = (HERE / "inputs/receiver_cpuapp.bin").read_bytes()
    new_cpurad = (HERE / "inputs/receiver_cpurad.bin").read_bytes()

    if old_cpuapp != new_cpuapp:
        raise ValueError("receiver CPUAPP differs from 0.0.1.9")
    diff_offsets = [
        index
        for index, (a, b) in enumerate(zip(old_cpurad, new_cpurad))
        if a != b
    ]
    if diff_offsets != [0x2101]:
        raise ValueError(f"unexpected receiver CPURAD differences: {diff_offsets}")
    if len(old_cpurad) != len(new_cpurad):
        raise ValueError("receiver CPURAD size changed")

    # Confirm the one-byte change is outside every old function body, and that
    # all bytes inside old function bodies remain identical.
    old_functions = list(
        csv.DictReader(
            (OLD / "ghidra-output/receiver_cpurad/functions.tsv").open(
                encoding="utf-8"
            ),
            delimiter="\t",
        )
    )
    changed_address = 0x0E0B1000 + diff_offsets[0]
    for row in old_functions:
        for part in row["body_ranges"].split(";"):
            begin_text, end_text = part.split("-")
            begin, end = int(begin_text, 16), int(end_text, 16)
            if begin <= changed_address < end:
                raise ValueError(f"changed byte is inside function {row['entry']}")
            if old_cpurad[begin - 0x0E0B1000 : end - 0x0E0B1000] != new_cpurad[
                begin - 0x0E0B1000 : end - 0x0E0B1000
            ]:
                raise ValueError(f"function bytes changed in {row['entry']}")

    evidence = {
        "roles": {},
        "source_lab": OLD.relative_to(HERE.parents[1]).as_posix(),
        "mouse_reuse": False,
        "reason_mouse": "1.10 mouse code and layout changed materially",
    }
    for role, old_raw, new_raw, comparison in [
        ("receiver_cpuapp", old_cpuapp, new_cpuapp, "byte-identical image"),
        (
            "receiver_cpurad",
            old_cpurad,
            new_cpurad,
            "one data byte changed outside all function bodies; all function-body bytes identical",
        ),
    ]:
        source = OLD / "seeds" / f"{role}.seeds.csv"
        target = SEEDS / f"{role}.seeds.csv"
        lines = source.read_text(encoding="utf-8").splitlines()
        entries = [line for line in lines if line.strip() and not line.startswith("#")]
        target.write_text("\n".join(lines) + "\n", encoding="utf-8")
        evidence["roles"][role] = {
            "comparison": comparison,
            "old_raw_sha256": hashlib.sha256(old_raw).hexdigest(),
            "new_raw_sha256": hashlib.sha256(new_raw).hexdigest(),
            "seed_source": source.relative_to(HERE.parents[1]).as_posix(),
            "seed_source_sha256": sha256(source),
            "new_seed_sha256": sha256(target),
            "seed_count": len(entries),
        }
        print(role, comparison, "seed_count", len(entries))
    evidence["receiver_cpurad_changed_address"] = hex(changed_address)
    (HERE / "evidence").mkdir(parents=True, exist_ok=True)
    (HERE / "evidence/legacy-seed-import.json").write_text(
        json.dumps(evidence, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
