"""Compare the verified 1.10 stock images against the 0.0.1.9 baseline.

The comparison separates:
  * binary identity/length/address changes;
  * a monotonic high-confidence function mapping based on normalized
    disassembly;
  * manually verified functional changes in the mouse image.
"""
from __future__ import annotations

from pathlib import Path
import bisect
import collections
import csv
import difflib
import hashlib
import json
import re

from capstone import CS_ARCH_ARM, CS_MODE_THUMB, Cs


HERE = Path(__file__).resolve().parent
LAB = HERE.parent
OLD = LAB / "whole-firmware"
EVIDENCE = HERE / "evidence"
OBASE = NBASE = 0x0E067000

ROLES = {
    "mouse_cpurad": {
        "old_hex": OLD / "inputs/mouse_cpurad.bin",
        "new_hex": HERE / "inputs/mouse_cpurad.bin",
        "old_range": (0x0E067000, 0x0E091EA4),
        "new_range": (0x0E067000, 0x0E091F94),
        "old_copies": ((0x0E08A570, 0x23001C58, 0x4D88), (0x0E08F2F8, 0x230069E0, 0x2B98)),
        "new_copies": ((0x0E08A660, 0x23001C58, 0x4D88), (0x0E08F3E8, 0x230069E0, 0x2B98)),
    },
    "receiver_cpuapp": {
        "old_hex": OLD / "inputs/receiver_cpuapp.bin",
        "new_hex": HERE / "inputs/receiver_cpuapp.bin",
        "old_range": (0x0E03A800, 0x0E045044),
        "new_range": (0x0E03A800, 0x0E045044),
    },
    "receiver_cpurad": {
        "old_hex": OLD / "inputs/receiver_cpurad.bin",
        "new_hex": HERE / "inputs/receiver_cpurad.bin",
        "old_range": (0x0E0B1000, 0x0E0C7D84),
        "new_range": (0x0E0B1000, 0x0E0C7D84),
    },
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def normalize_instruction(ins) -> str:
    operand = ins.op_str
    if ins.mnemonic.startswith(("b", "bl", "adr")) or "[pc" in operand:
        operand = re.sub(r"0x[0-9a-f]+", "ADDR", operand)
    else:
        operand = re.sub(
            r"0x[0-9a-f]+",
            lambda m: "ADDR" if int(m.group(0), 16) > 0xFFFF else m.group(0),
            operand,
        )
    return ins.mnemonic + ((" " + operand) if operand else "")


def first_tokens(md, raw: bytes, base: int, address: int, count: int = 8) -> list[str]:
    tokens = []
    for ins in md.disasm(raw[address - base : address - base + 100], address):
        tokens.append(normalize_instruction(ins))
        if len(tokens) >= count:
            break
    return tokens


def full_tokens(md, raw: bytes, base: int, body_ranges: str) -> list[str]:
    tokens = []
    for part in body_ranges.split(";"):
        begin_text, end_text = part.split("-")
        begin, end = int(begin_text, 16), int(end_text, 16)
        for ins in md.disasm(raw[begin - base : end - base], begin):
            tokens.append(normalize_instruction(ins))
    return tokens


def load_functions(root: Path, role: str):
    return list(
        csv.DictReader(
            (root / "ghidra-output" / role / "functions.tsv").open(
                encoding="utf-8"
            ),
            delimiter="\t",
        )
    )


def main() -> None:
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    md.skipdata = True
    old_summary = load_json(OLD / "evidence/whole-summary.json")
    new_summary = load_json(EVIDENCE / "v110-summary.json")
    evidence = {
        "schema": 1,
        "baseline": "whole-firmware 0.0.1.9 full readable stock set",
        "current": "1.10 official readable stock set",
        "images": {},
        "mouse_function_mapping": {},
        "verified_changes": {},
    }

    for role, facts in ROLES.items():
        old_raw = facts["old_hex"].read_bytes()
        new_raw = facts["new_hex"].read_bytes()
        differences = [
            index
            for index, (a, b) in enumerate(zip(old_raw, new_raw))
            if a != b
        ]
        row = {
            "old_raw_sha256": sha256(facts["old_hex"]),
            "new_raw_sha256": sha256(facts["new_hex"]),
            "old_raw_bytes": len(old_raw),
            "new_raw_bytes": len(new_raw),
            "raw_length_delta": len(new_raw) - len(old_raw),
            "binary_identical": old_raw == new_raw,
            "differing_byte_count_same_offset": len(differences),
            "old_functions": old_summary["images"][role]["functions"],
            "new_functions": new_summary["images"][role]["functions"],
            "old_thunks": old_summary["images"][role]["thunks"],
            "new_thunks": new_summary["images"][role]["thunks"],
            "old_instructions": old_summary["images"][role]["instructions"],
            "new_instructions": new_summary["images"][role]["instructions"],
            "old_instruction_bytes": old_summary["images"][role]["instruction_bytes"],
            "new_instruction_bytes": new_summary["images"][role]["instruction_bytes"],
        }
        if len(differences) <= 8 and len(old_raw) == len(new_raw):
            row["differing_bytes"] = [
                {
                    "address": hex(facts["old_range"][0] + index),
                    "old": hex(old_raw[index]),
                    "new": hex(new_raw[index]),
                }
                for index in differences
            ]
        if role != "mouse_cpurad":
            old_starts = {int(r["entry"], 16) for r in load_functions(OLD, role)}
            new_starts = {int(r["entry"], 16) for r in load_functions(HERE, role)}
            row["function_start_set_identical"] = old_starts == new_starts
        if role == "receiver_cpurad" and len(old_raw) == len(new_raw):
            index = differences[0]
            address = facts["old_range"][0] + index
            word_address = address & ~3
            old_word = int.from_bytes(
                old_raw[word_address - facts["old_range"][0] : word_address - facts["old_range"][0] + 4],
                "little",
            )
            new_word = int.from_bytes(
                new_raw[word_address - facts["old_range"][0] : word_address - facts["old_range"][0] + 4],
                "little",
            )
            row["changed_data_word"] = {
                "address": hex(word_address),
                "old": hex(old_word),
                "new": hex(new_word),
                "old_bytes": old_raw[
                    word_address - facts["old_range"][0] : word_address - facts["old_range"][0] + 4
                ].hex(" "),
                "new_bytes": new_raw[
                    word_address - facts["old_range"][0] : word_address - facts["old_range"][0] + 4
                ].hex(" "),
                "referenced_by_function": "0x0e0b2ec4",
                "usage": "case 0x81 copies this word to response buffer at puVar18+8",
            }
        evidence["images"][role] = row

    # Mouse function mapping from raw-flash, non-thunk functions.
    old_rows = load_functions(OLD, "mouse_cpurad")
    new_rows = load_functions(HERE, "mouse_cpurad")
    old_raw = ROLES["mouse_cpurad"]["old_hex"].read_bytes()
    new_raw = ROLES["mouse_cpurad"]["new_hex"].read_bytes()
    old_normal = sorted(
        [
            row
            for row in old_rows
            if row["thunk"] != "true" and 0x0E067000 <= int(row["entry"], 16) < 0x0E091EA4
        ],
        key=lambda row: int(row["entry"], 16),
    )
    new_normal = sorted(
        [
            row
            for row in new_rows
            if row["thunk"] != "true" and 0x0E067000 <= int(row["entry"], 16) < 0x0E091F94
        ],
        key=lambda row: int(row["entry"], 16),
    )
    old_full = [full_tokens(md, old_raw, OBASE, row["body_ranges"]) for row in old_normal]
    new_full = [full_tokens(md, new_raw, NBASE, row["body_ranges"]) for row in new_normal]
    old_first = [" ; ".join(first_tokens(md, old_raw, OBASE, int(row["entry"], 16))) for row in old_normal]
    new_first = [" ; ".join(first_tokens(md, new_raw, NBASE, int(row["entry"], 16))) for row in new_normal]
    old_full_keys = [" ; ".join(tokens) for tokens in old_full]
    new_full_keys = [" ; ".join(tokens) for tokens in new_full]
    old_first_counts = collections.Counter(old_first)
    new_first_counts = collections.Counter(new_first)
    old_full_counts = collections.Counter(old_full_keys)
    new_full_counts = collections.Counter(new_full_keys)

    candidates = set()
    for i, signature in enumerate(old_first):
        if old_first_counts[signature] == 1 and new_first_counts[signature] == 1:
            j = new_first.index(signature)
            ratio = difflib.SequenceMatcher(
                None, old_full[i], new_full[j], autojunk=False
            ).ratio()
            if ratio >= 0.85:
                candidates.add((i, j))
    for i, signature in enumerate(old_full_keys):
        if old_full_counts[signature] == 1 and new_full_counts[signature] == 1:
            candidates.add((i, new_full_keys.index(signature)))

    by_old = collections.defaultdict(set)
    by_new = collections.defaultdict(set)
    for i, j in candidates:
        by_old[i].add(j)
        by_new[j].add(i)
    unique_pairs = sorted(
        (i, next(iter(js)))
        for i, js in by_old.items()
        if len(js) == 1 and len(by_new[next(iter(js))]) == 1
    )
    # Longest increasing subsequence by destination index, preserving source
    # function order across the heavily relaid-out binary.
    tails = []
    tail_indices = []
    previous = [-1] * len(unique_pairs)
    for k, (_i, j) in enumerate(unique_pairs):
        position = bisect.bisect_left(tails, j)
        if position == len(tails):
            tails.append(j)
            tail_indices.append(k)
        else:
            tails[position] = j
            tail_indices[position] = k
        previous[k] = tail_indices[position - 1] if position else -1
    anchors = []
    cursor = tail_indices[-1] if tail_indices else -1
    while cursor >= 0:
        anchors.append(unique_pairs[cursor])
        cursor = previous[cursor]
    anchors.reverse()

    mapping_rows = []
    exact_sequences = 0
    differing_sequences = 0
    for i, j in anchors:
        equal = old_full[i] == new_full[j]
        if equal:
            exact_sequences += 1
        else:
            differing_sequences += 1
        mapping_rows.append(
            {
                "old_entry": old_normal[i]["entry"],
                "new_entry": new_normal[j]["entry"],
                "old_body_bytes": old_normal[i]["body_bytes"],
                "new_body_bytes": new_normal[j]["body_bytes"],
                "old_instruction_count": len(old_full[i]),
                "new_instruction_count": len(new_full[j]),
                "normalized_sequence_equal": str(equal).lower(),
                "old_name": old_normal[i]["name"],
                "new_name": new_normal[j]["name"],
            }
        )
    mapping_path = EVIDENCE / "mouse-1.09-to-1.10-functions.tsv"
    with mapping_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=list(mapping_rows[0]),
            delimiter="\t",
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(mapping_rows)
    old_indices = {i for i, _j in anchors}
    new_indices = {j for _i, j in anchors}
    evidence["mouse_function_mapping"] = {
        "method": (
            "non-thunk raw-flash functions; unique normalized first-8-instruction "
            "signature with full-sequence similarity >=0.85, plus unique exact "
            "full normalized sequence; one-to-one candidates; longest monotonic "
            "subset"
        ),
        "old_normal_flash_functions": len(old_normal),
        "new_normal_flash_functions": len(new_normal),
        "anchors": len(anchors),
        "equal_normalized_instruction_sequences": exact_sequences,
        "different_normalized_instruction_sequences": differing_sequences,
        "unmatched_old": len(old_normal) - len(old_indices),
        "unmatched_new": len(new_normal) - len(new_indices),
        "mapping_tsv": mapping_path.relative_to(HERE).as_posix(),
    }

    # Verified functional changes in the mouse CPURAD. These are manual findings
    # anchored to the generated C files and the binary constants.
    evidence["verified_changes"] = {
        "new_cpuapp_validation_block": {
            "new_functions": {
                "0x0e06c350": "CRC-32 over application-core range; polynomial 0xedb88320",
                "0x0e06c394": "write-and-verify wrapper around a 0x0e08480a memcpy call",
                "0x0e06c3c4": "application-core signature/CRC check, conditional patch writes, and 16-byte record update",
                "0x0e080382": "memory/cache preparation helper before comparison",
                "0x0e080396": "helper calling 0x0e080382 then byte comparison",
            },
            "application_core_range": ["0x0e030000", "0x0e037f00"],
            "signature_addresses": ["0x0e0349c0", "0x0e037f00"],
            "comparison_sources": ["0x0e089f63", "0x0e089f73", "0x0e089f83"],
            "expected_crc32": ["0x9c10236c", "0x3b43cfb5"],
            "recognized_variants": {
                "signature_0x0e089f63": {
                    "compared_at": "0x0e0349c0",
                    "length": 16,
                    "expected_crc32": "0x3b43cfb5",
                },
                "signature_0x0e089f73": {
                    "compared_at": "0x0e0349c0",
                    "length": 16,
                    "expected_crc32": "0x9c10236c",
                    "already_patched_check": {
                        "address": "0x0e037f00",
                        "length": 0x60,
                        "source": "0x0e089f83",
                    },
                },
            },
            "conditional_write_targets": {
                "0x0e0349c0": "16 bytes from 0x0e089f63",
                "0x0e037f00": "96 bytes from 0x0e089f83",
            },
            "write_helper_chain": (
                "0x0e06c394 -> vtable +4 at 0x0e08480a -> memcpy (0x0e088668) "
                "to 0x0e000000 + offset -> memory barrier and 0x0e080396 verification"
            ),
            "record_address": "0x0e1ff7f0",
            "record_magic": "0x43505546",
            "record_counter_max": 3,
            "status_address": "0x2300e1bb",
            "caller_old": "0x0e06e840",
            "caller_new": "0x0e06e864",
            "caller_extra_call_target": "0x0e06c3c4",
            "binary_constant_search": {
                "0xedb88320": {"old": 0, "new": 1},
                "0x0e030000": {"old": 0, "new": 1},
                "0x0e0349c0": {"old": 0, "new": 1},
                "0x0e037f00": {"old": 0, "new": 2},
                "0x0e1ff7f0": {"old": 0, "new": 1},
                "0x43505546": {"old": 0, "new": 1},
                "0x9c10236c": {"old": 0, "new": 1},
                "0x3b43cfb5": {"old": 0, "new": 1},
            },
            "interpretation": (
                "New CPURAD boot-time logic that recognizes two application-core "
                "firmware variants by byte signatures and CRC-32, conditionally copies "
                "a 16-byte block and a 96-byte block into the application-core image, "
                "and updates a 16-byte magic/counter record. The 96-byte block decodes "
                "as Thumb code that touches 0x5f99c000 and 0xe000e100 register ranges. "
                "The 1.10 mouse installer supplies only the CPURAD image, so the "
                "application-core bytes at 0x0e030000 are not part of the readable "
                "1.10 package."
            ),
        },
        "shutdown_path": {
            "old_function": "0x0e06d538",
            "new_function": "0x0e06d56c",
            "deviation": (
                "The 1.09 shutdown function sets two fields to 1 at offsets +0x44 and "
                "+0x20044 of the object loaded from DAT_0e06d66c. The 1.10 successor "
                "retains the surrounding call sequence but omits those stores; no "
                "write with offset 0x20044 remains in the 1.10 mouse image."
            ),
        },
        "inlining_or_outlining_only": [
            {
                "old": ["0x0e06a0a4", "0x0e06a0dc"],
                "new": "0x0e072d8c",
                "note": "two old helper bodies are inlined at the end of the 1.10 motion callback",
            },
            {
                "old": ["0x0e073588"],
                "new": "0x0e07381c",
                "note": "old wrapper is inlined into the 1.10 scheduler function",
            },
            {
                "old_inline_blocks": "0x0e08c980",
                "new_helpers": ["0x0e08be8c", "0x0e08ca4c"],
                "note": "two inline blocks were outlined as helper functions",
            },
        ],
        "layout": {
            "old_mouse_hex_bytes": 494603,
            "new_mouse_hex_bytes": 495249,
            "old_raw_end": "0x0e091ea4",
            "new_raw_end": "0x0e091f94",
            "raw_growth_bytes": 240,
            "old_copy_sources": ["0x0e08a570", "0x0e08f2f8"],
            "new_copy_sources": ["0x0e08a660", "0x0e08f3e8"],
            "copy_destinations_unchanged": ["0x23001c58", "0x230069e0"],
            "copy_sizes_unchanged": ["0x4d88", "0x2b98"],
        },
    }

    EVIDENCE.mkdir(exist_ok=True)
    (EVIDENCE / "version-diff.json").write_text(
        json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(evidence["images"], ensure_ascii=False, indent=2))
    print(json.dumps(evidence["mouse_function_mapping"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
