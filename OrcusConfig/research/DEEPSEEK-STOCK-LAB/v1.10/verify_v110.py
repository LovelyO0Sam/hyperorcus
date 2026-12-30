"""Verify the extracted 1.10 inputs, Ghidra deliverables, and comparisons."""
from __future__ import annotations

from pathlib import Path
import csv
import hashlib
import json
import re
import struct
import sys


HERE = Path(__file__).resolve().parent
LAB = HERE.parent
ORCUS = HERE.parents[2]
OLD = LAB / "whole-firmware"
INPUTS = HERE / "inputs"
OUT = HERE / "ghidra-output"
EVIDENCE = HERE / "evidence"


EXPECTED = {
    "mouse_cpurad": {
        "hex_sha256": "1fc5cfc8803edb9d79aa001f13b43ff52ffb90067386a07d0c4fd5468a972244",
        "hex_bytes": 495249,
        "base": 0x0E067000,
        "end": 0x0E091F94,
        "raw_bytes": 176020,
        "functions": 1663,
        "thunks": 132,
        "instructions": 67139,
        "instruction_bytes": 171958,
        "outside": 0,
        "unassigned_clusters": 0,
    },
    "receiver_cpuapp": {
        "hex_sha256": "d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1",
        "hex_bytes": 121267,
        "base": 0x0E03A800,
        "end": 0x0E045044,
        "raw_bytes": 43076,
        "functions": 442,
        "thunks": 10,
        "instructions": 11957,
        "instruction_bytes": 31442,
        "outside": 0,
        "unassigned_clusters": 0,
    },
    "receiver_cpurad": {
        "hex_sha256": "c174d9113ed525d817dd82282fb9d02282babfd1f259f374b8f1df4ff6e9b53a",
        "hex_bytes": 263337,
        "base": 0x0E0B1000,
        "end": 0x0E0C7D84,
        "raw_bytes": 93572,
        "functions": 1126,
        "thunks": 94,
        "instructions": 31950,
        "instruction_bytes": 82794,
        "outside": 10,
        "unassigned_clusters": 1,
    },
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def tsv(path: Path):
    return list(csv.DictReader(path.open(encoding="utf-8"), delimiter="\t"))


def verify_manifest() -> int:
    manifest = HERE / "SHA256SUMS.txt"
    if not manifest.is_file():
        return 0
    count = 0
    for line in manifest.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, filename = line.split("  ", 1)
        assert re.fullmatch(r"[0-9a-f]{64}", digest), filename
        target = HERE / filename
        assert target.is_file(), filename
        assert sha256(target) == digest, filename
        count += 1
    return count


def main() -> None:
    sys.path.insert(0, str(ORCUS / "bin/source"))
    from superlamzu.hexfile import Image  # noqa: E402

    extraction = load_json(EVIDENCE / "extraction.json")
    summary = load_json(EVIDENCE / "v110-summary.json")
    diff = load_json(EVIDENCE / "version-diff.json")
    assert extraction["packages"]["mouse"]["firmware"].__len__() == 1
    assert extraction["packages"]["receiver"]["firmware"].__len__() == 2
    assert [row["role"] for row in extraction["packages"]["mouse"]["firmware"]] == [
        "mouse_cpurad"
    ]
    assert {row["role"] for row in extraction["packages"]["receiver"]["firmware"]} == {
        "receiver_cpuapp",
        "receiver_cpurad",
    }
    assert not any(
        row["role"] == "mouse_cpuapp"
        for package in extraction["packages"].values()
        for row in package["firmware"]
    )

    # Re-verify extracted plaintext images and raw conversions.
    for role, expected in EXPECTED.items():
        hex_path = INPUTS / f"{role}.hex"
        raw_path = INPUTS / f"{role}.bin"
        assert sha256(hex_path) == expected["hex_sha256"], role
        assert hex_path.stat().st_size == expected["hex_bytes"], role
        image = Image(hex_path)
        assert (image.base, image.end) == (expected["base"], expected["end"]), role
        assert len(image.data) == expected["raw_bytes"], role
        assert raw_path.read_bytes() == image.data, role
        extraction_role = extraction["roles"][role]
        assert extraction_role["sha256"] == expected["hex_sha256"], role
        assert extraction_role["hex_bytes"] == expected["hex_bytes"], role
        assert extraction_role["raw_bytes"] == expected["raw_bytes"], role

    # The 1.10 mouse package still contains only one firmware payload, CPURAD.
    mouse_config = (HERE / "inputs/metadata/mouse.Config.ini").read_text(encoding="ascii")
    assert "FwVersion =00.00.01.10" in mouse_config
    assert "FWFile =1.hex" in mouse_config
    assert "FWFile2 = " in mouse_config
    receiver_config = (HERE / "inputs/metadata/receiver.Config.ini").read_text(encoding="ascii")
    assert "FWFile =1.hex" in receiver_config
    assert "FWFile2 =2.hex" in receiver_config

    totals = summary["totals"]
    assert totals["functions"] == 3231
    assert totals["thunks"] == 236
    assert totals["decompiled_c_files"] == 3231
    assert totals["decompiled_c_bytes"] == 3072850
    assert totals["instructions"] == 111046
    assert totals["instruction_bytes"] == 286194
    assert totals["instruction_bytes_outside_functions"] == 10
    assert totals["unresolved_code_references"] == 0
    assert totals["warning_files"] == 617
    assert totals["warning_lines"] == 1329

    for role, expected in EXPECTED.items():
        value = summary["images"][role]
        for key in (
            "functions",
            "thunks",
            "instructions",
            "instruction_bytes",
        ):
            assert value[key] == expected[key], (role, key, value[key], expected[key])
        assert value["instruction_bytes_outside_functions"] == expected["outside"], role
        assert value["unresolved_code_references"] == 0, role
        assert len(value["unassigned_clusters"]) == expected["unassigned_clusters"], role
        assert value["decompiled_functions"] == expected["functions"], role
        assert value["decompiled_c_files"] == expected["functions"], role
        if role == "receiver_cpurad":
            assert value["unassigned_clusters"][0]["start"] == "0xe0c3200"
            assert value["unassigned_clusters"][0]["instructions"] == "5"
        rows = tsv(OUT / role / "functions.tsv")
        assert len(rows) == expected["functions"], role
        assert all(row["decompile_ok"] == "true" for row in rows), role
        expected_c = {Path(row["code_file"]).name for row in rows}
        actual_c = {path.name for path in (OUT / role / "functions").glob("*.c")}
        assert expected_c == actual_c, (role, len(expected_c ^ actual_c))
        assert not tsv(OUT / role / "unresolved-code-references.tsv"), role

    # Verify byte-level version identity/differences.
    old_cpuapp = (OLD / "inputs/receiver_cpuapp.bin").read_bytes()
    new_cpuapp = (INPUTS / "receiver_cpuapp.bin").read_bytes()
    assert old_cpuapp == new_cpuapp
    old_rad = (OLD / "inputs/receiver_cpurad.bin").read_bytes()
    new_rad = (INPUTS / "receiver_cpurad.bin").read_bytes()
    diff_bytes = [i for i, (a, b) in enumerate(zip(old_rad, new_rad)) if a != b]
    assert diff_bytes == [0x2101]
    assert old_rad[0x2101] == 0x09 and new_rad[0x2101] == 0x0A
    assert old_rad[0x2100:0x2104] == bytes.fromhex("01 09 00 36")
    assert new_rad[0x2100:0x2104] == bytes.fromhex("01 0a 00 36")
    assert len((INPUTS / "mouse_cpurad.bin").read_bytes()) == 176020
    assert len((OLD / "inputs/mouse_cpurad.bin").read_bytes()) == 175780

    # The delivered receiver pseudocode is the verified 0.0.1.9 analysis of
    # the code-identical receiver cores.
    for role in ("receiver_cpuapp", "receiver_cpurad"):
        old_dir = OLD / "ghidra-output" / role
        new_dir = OUT / role
        old_files = {
            path.relative_to(old_dir).as_posix(): sha256(path)
            for path in old_dir.rglob("*")
            if path.is_file()
        }
        new_files = {
            path.relative_to(new_dir).as_posix(): sha256(path)
            for path in new_dir.rglob("*")
            if path.is_file()
        }
        assert old_files == new_files, role

    # New mouse block, new call in main init, and removed shutdown stores.
    old_mouse = {int(row["entry"], 16): row for row in tsv(OLD / "ghidra-output/mouse_cpurad/functions.tsv")}
    new_mouse = {int(row["entry"], 16): row for row in tsv(OUT / "mouse_cpurad/functions.tsv")}
    for address in (0x0E06C350, 0x0E06C394, 0x0E06C3C4, 0x0E080382, 0x0E080396):
        assert address in new_mouse and address not in old_mouse, hex(address)
    old_main = (OLD / "ghidra-output/mouse_cpurad/functions/0x0e06e840.c").read_text(
        encoding="utf-8", errors="replace"
    )
    new_main = (OUT / "mouse_cpurad/functions/0x0e06e864.c").read_text(
        encoding="utf-8", errors="replace"
    )
    assert "FUN_0e06c3c4" not in old_main
    assert "FUN_0e06c3c4" in new_main
    old_shutdown = (OLD / "ghidra-output/mouse_cpurad/functions/0x0e06d538.c").read_text(
        encoding="utf-8", errors="replace"
    )
    new_shutdown = (OUT / "mouse_cpurad/functions/0x0e06d56c.c").read_text(
        encoding="utf-8", errors="replace"
    )
    assert "0x20044" in old_shutdown
    assert "0x20044" not in new_shutdown
    # The new block's comparison/CRC constants live in its literal pool.
    new_mouse_raw = (INPUTS / "mouse_cpurad.bin").read_bytes()
    for address, constant in (
        (0x0E06C388, 0x0E030000),
        (0x0E06C38C, 0xEDB88320),
        (0x0E06C390, 0x0E037F00),
        (0x0E06C49C, 0x0E088F78),
        (0x0E06C4A0, 0x2300E1BB),
        (0x0E06C4A4, 0x0E089F63),
        (0x0E06C4A8, 0x0E0349C0),
        (0x0E06C4AC, 0x0E089F83),
        (0x0E06C4B0, 0x0E037F00),
        (0x0E06C4B4, 0x9C10236C),
        (0x0E06C4B8, 0x0E089F73),
        (0x0E06C4BC, 0x3B43CFB5),
        (0x0E06C4C0, 0x0E1FF7F0),
        (0x0E06C4C4, 0x43505546),
    ):
        offset = address - 0x0E067000
        assert struct.unpack_from("<I", new_mouse_raw, offset)[0] == constant, hex(address)
    for address in (0x0E06C350, 0x0E06C394, 0x0E06C3C4, 0x0E080382, 0x0E080396):
        assert (OUT / f"mouse_cpurad/functions/0x{address:08x}.c").is_file()
    # Data-word version in receiver CPURAD.
    receiver_word_c = (OUT / "receiver_cpurad/functions/0x0e0b2ec4.c").read_text(
        encoding="utf-8", errors="replace"
    )
    assert "DAT_0e0b3100" in receiver_word_c

    assert diff["images"]["receiver_cpuapp"]["binary_identical"] is True
    assert diff["images"]["receiver_cpuapp"]["function_start_set_identical"] is True
    assert diff["images"]["receiver_cpurad"]["differing_byte_count_same_offset"] == 1
    assert diff["images"]["receiver_cpurad"]["function_start_set_identical"] is True
    assert diff["mouse_function_mapping"]["anchors"] == 1266
    mapping_rows = tsv(EVIDENCE / "mouse-1.09-to-1.10-functions.tsv")
    assert len(mapping_rows) == 1266
    assert sum(row["normalized_sequence_equal"] == "true" for row in mapping_rows) == 1255
    assert sum(row["normalized_sequence_equal"] == "false" for row in mapping_rows) == 11
    assert diff["verified_changes"]["new_cpuapp_validation_block"]["new_functions"].keys() == {
        "0x0e06c350",
        "0x0e06c394",
        "0x0e06c3c4",
        "0x0e080382",
        "0x0e080396",
    }

    verify_text = "\n".join(
        [
            "ORCUS/Crystal 1.10 official-stock verification",
            "source installers verified by extraction: 2",
            "embedded firmware HEX verified in installer payloads: 3/3",
            "embedded mouse firmware members: 1 (CPURAD only)",
            "extracted HEX images verified: 3/3",
            "raw BIN matches HEX payloads: 3/3",
            "decompiled Ghidra functions: 3231",
            "decompiled C files: 3231 (3,072,850 bytes)",
            "instructions: 111046; instruction bytes: 286194",
            "instruction bytes outside functions: 10 (five data-like instructions in receiver CPURAD)",
            "unresolved code references: 0",
            "Ghidra warning files: 617; warning lines: 1329",
            "receiver CPUAPP binary identical to 0.0.1.9: yes",
            "receiver CPURAD differing bytes vs 0.0.1.9: 1 at 0xe0b3101 (09 -> 0a)",
            "mouse CPURAD raw growth vs 0.0.1.9: 175780 -> 176020 bytes (+240)",
            "mouse high-confidence monotonic function anchors: 1266; equal normalized instruction sequences: 1255; differing: 11",
            "mouse CPUAPP independent readable image present: no",
            "new mouse CPURAD code reads/validates CPUAPP area 0x0e030000..0x0e037f00",
            "manifest verification: checked if present",
        ]
    ) + "\n"
    (HERE / "VERIFY.txt").write_text(verify_text, encoding="utf-8")
    print(verify_text, end="")
    print("manifest files verified: " + str(verify_manifest()))


if __name__ == "__main__":
    main()
