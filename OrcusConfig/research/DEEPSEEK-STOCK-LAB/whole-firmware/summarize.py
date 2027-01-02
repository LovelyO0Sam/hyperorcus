"""Aggregate the whole-image Ghidra decompilation into indexes and evidence."""
from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
import csv
import hashlib
import json
import re


HERE = Path(__file__).resolve().parent
LAB = HERE.parent
OUT = HERE / "ghidra-output"
EVIDENCE = HERE / "evidence"

ROLES = {
    "mouse_cpurad": {
        "title": "ORCUS 鼠标 CPURAD",
        "source": "DM198_8K_Mouse_54H20_capurad_code_v0.0.1.9_20261018.hex",
        "sha256": "a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed",
        "defined_bytes": 175770,
        "raw_span_bytes": 175780,
        "copies": ((0x0E08A570, 0x23001C58, 0x4D88), (0x0E08F2F8, 0x230069E0, 0x2B98)),
    },
    "receiver_cpuapp": {
        "title": "Crystal 接收器 CPUAPP",
        "source": "DM198_8K_Dongle_54H20_capuapp_code_v0.0.1.9_20261018.hex",
        "sha256": "d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1",
        "defined_bytes": 43056,
        "raw_span_bytes": 43076,
        "copies": (),
    },
    "receiver_cpurad": {
        "title": "Crystal 接收器 CPURAD",
        "source": "DM198_8K_Dongle_54H20_capurad_code_v0.0.1.9_20261018.hex",
        "sha256": "3c78ed550e27544dda29ad9ac573768f2088fd6fc899fa7114a72496266bf4d3",
        "defined_bytes": 93564,
        "raw_span_bytes": 93572,
        "copies": ((0x0E0C3ABC, 0x230017A0, 0x2240), (0x0E0C5CFC, 0x230039E0, 0x2080)),
    },
}


def load_json(path: Path):
    return json.loads(path.read_text("utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def warning_category(message: str) -> str:
    message = message.strip()
    patterns = [
        (r"Treating indirect jump as call", "Treating indirect jump as call"),
        (r"Could not recover jumptable", "Could not recover switch/jump table"),
        (r"Globals starting with '_' overlap smaller symbols", "Globals overlap smaller symbols"),
        (r"Control flow encountered bad instruction data", "Bad instruction data in control flow"),
        (r"Bad instruction - Truncating control flow", "Bad instruction truncation"),
        (r"Do nothing block with infinite loop", "Do-nothing infinite loop block"),
        (r"Removing unreachable block", "Removing unreachable block"),
        (r"Type propagation algorithm not settling", "Type propagation not settling"),
        (r"Could not follow disassembly flow", "Could not follow disassembly flow"),
        (r"Unable to resolve constructor", "Unable to resolve constructor"),
        (r"Failed to construct", "Failed to construct"),
        (r"Unknown calling convention", "Unknown calling convention"),
    ]
    for pattern, name in patterns:
        if re.search(pattern, message):
            return name
    return re.sub(r" at 0x[0-9a-fA-F]+.*$", "", message)[:120]


def main() -> None:
    EVIDENCE.mkdir(exist_ok=True)
    base_recovery = load_json(LAB / "evidence/recovery.json")
    helper_catalogue = load_json(LAB / "evidence/helper-candidates.json")
    known_aliases = defaultdict(list)
    for row in base_recovery["functions"]:
        known_aliases[(row["image_role"], row["start"])].append(
            "V5:" + row["label"]
        )
    for helper in helper_catalogue["roles"]["mouse_cpurad"]["helpers"]:
        known_aliases[("mouse_cpurad", helper["start"])].append(
            "helper:" + helper["label"]
        )
    for helper in helper_catalogue["roles"]["receiver_cpurad"]["helpers"]:
        known_aliases[("receiver_cpurad", helper["start"])].append(
            "helper:" + helper["label"]
        )

    all_rows = []
    summary_roles = {}
    warning_categories_total = Counter()
    warning_files_total = 0
    warning_lines_total = 0
    total_c_files = 0
    total_c_bytes = 0
    total_functions = 0
    total_decompiled = 0
    total_thunks = 0
    total_instructions = 0
    total_instruction_bytes = 0
    total_outside = 0

    for role, facts in ROLES.items():
        role_dir = OUT / role
        tsv_path = role_dir / "functions.tsv"
        rows = list(csv.DictReader(tsv_path.open(encoding="utf-8"), delimiter="\t"))
        starts = {int(row["entry"], 16) for row in rows}
        expected_files = {
            Path(row["code_file"]).name
            for row in rows
            if row["code_file"]
        }
        code_dir = role_dir / "functions"
        existing_files = {p.name for p in code_dir.glob("*.c")}
        removed_stale = sorted(existing_files - expected_files)
        for name in removed_stale:
            (code_dir / name).unlink()
        missing = sorted(expected_files - existing_files)
        if missing:
            raise SystemExit(f"{role}: missing decompiled files: {missing[:5]}")

        warning_categories = Counter()
        role_warning_files = 0
        role_warning_lines = 0
        per_entry_warnings = {}
        code_bytes = 0
        for row in rows:
            code_path = role_dir / row["code_file"]
            text = code_path.read_text("utf-8", errors="replace")
            code_bytes += len(text)
            lines = [line for line in text.splitlines() if "WARNING:" in line]
            per_entry_warnings[row["entry"]] = len(lines)
            if lines:
                role_warning_files += 1
            role_warning_lines += len(lines)
            for line in lines:
                category = warning_category(line.split("WARNING:", 1)[1])
                warning_categories[category] += 1
                warning_categories_total[category] += 1
        warning_files_total += role_warning_files
        warning_lines_total += role_warning_lines

        coverage_summary = {}
        for line in (role_dir / "coverage-summary.txt").read_text("utf-8").splitlines():
            name, value = line.split("\t", 1)
            coverage_summary[name] = int(value) if value.isdigit() else value
        blocks = list(
            csv.DictReader(
                (role_dir / "coverage-by-block.tsv").open(encoding="utf-8"),
                delimiter="\t",
            )
        )
        unresolved = list(
            csv.DictReader(
                (role_dir / "unresolved-code-references.tsv").open(
                    encoding="utf-8"
                ),
                delimiter="\t",
            )
        )
        unassigned = list(
            csv.DictReader(
                (role_dir / "unassigned-clusters.tsv").open(encoding="utf-8"),
                delimiter="\t",
            )
        )

        # All V5 and first-round helper entries must be real Ghidra function
        # starts in the final whole-image analysis.
        v5_entries = [
            row
            for row in base_recovery["functions"]
            if row["image_role"] == role
        ]
        helper_entries = (
            helper_catalogue["roles"][role]["helpers"]
            if role in helper_catalogue["roles"]
            else []
        )
        v5_missing = [
            row["start"]
            for row in v5_entries
            if int(row["start"], 16) not in starts
        ]
        helper_missing = [
            row["start"]
            for row in helper_entries
            if int(row["start"], 16) not in starts
        ]

        pairs = set()
        for entry in starts:
            for source, destination, size in facts["copies"]:
                counterpart = None
                if destination <= entry < destination + size:
                    counterpart = source + (entry - destination)
                elif source <= entry < source + size:
                    counterpart = destination + (entry - source)
                if counterpart is not None and counterpart in starts:
                    pairs.add(tuple(sorted((entry, counterpart))))

        for row in rows:
            aliases = known_aliases.get((role, row["entry"]), [])
            all_rows.append(
                {
                    "image_role": role,
                    "entry": row["entry"],
                    "name": row["name"],
                    "body_bytes": row["body_bytes"],
                    "body_ranges": row["body_ranges"],
                    "thunk": row["thunk"],
                    "decompile_ok": row["decompile_ok"],
                    "warning_lines": per_entry_warnings[row["entry"]],
                    "known_aliases": " | ".join(aliases),
                    "code_file": f"ghidra-output/{role}/{row['code_file']}",
                }
            )

        thrifts = sum(1 for row in rows if row["thunk"] == "true")
        decompiled = sum(1 for row in rows if row["decompile_ok"] == "true")
        raw_block = next(block for block in blocks if block["block"] in ("ram", "RAM"))
        summary_roles[role] = {
            "source_file": facts["source"],
            "hex_sha256": facts["sha256"],
            "defined_bytes": facts["defined_bytes"],
            "raw_span_bytes": facts["raw_span_bytes"],
            "copies": [
                {
                    "source": hex(source),
                    "destination": hex(destination),
                    "size": size,
                }
                for source, destination, size in facts["copies"]
            ],
            "functions": len(rows),
            "decompiled_functions": decompiled,
            "thunks": thrifts,
            "instructions": coverage_summary["instructions"],
            "instruction_bytes": coverage_summary["instruction_bytes"],
            "instruction_bytes_outside_functions": coverage_summary[
                "instruction_bytes_outside_functions"
            ],
            "function_body_bytes": coverage_summary["function_body_bytes"],
            "unresolved_code_references": len(unresolved),
            "unassigned_clusters": unassigned,
            "decompiled_c_files": len(expected_files),
            "decompiled_c_bytes": code_bytes,
            "removed_stale_c_files": removed_stale,
            "warning_files": role_warning_files,
            "warning_lines": role_warning_lines,
            "warning_categories": dict(
                sorted(warning_categories.items(), key=lambda kv: (-kv[1], kv[0]))
            ),
            "raw_block": {
                "start": raw_block["start"],
                "end": raw_block["end"],
                "size": int(raw_block["size"]),
                "function_body_bytes": int(raw_block["function_body_bytes"]),
                "instruction_bytes": int(raw_block["instruction_bytes"]),
                "other_bytes": int(raw_block["other_bytes"]),
            },
            "all_blocks": blocks,
            "raw_instruction_coverage_of_defined_bytes": round(
                int(raw_block["instruction_bytes"]) / facts["defined_bytes"] * 100,
                3,
            ),
            "v5_entries_covered_as_function_starts": len(v5_entries)
            - len(v5_missing),
            "v5_entries_total": len(v5_entries),
            "helper_candidates_covered_as_function_starts": len(helper_entries)
            - len(helper_missing),
            "helper_candidates_total": len(helper_entries),
            "copy_counterpart_function_pairs": len(pairs),
        }
        value = summary_roles[role]
        if v5_missing or helper_missing:
            raise SystemExit(
                f"{role}: missing V5/helper entries {v5_missing[:3]} {helper_missing[:3]}"
            )
        total_functions += value["functions"]
        total_decompiled += value["decompiled_functions"]
        total_thunks += value["thunks"]
        total_instructions += value["instructions"]
        total_instruction_bytes += value["instruction_bytes"]
        total_outside += value["instruction_bytes_outside_functions"]
        total_c_files += value["decompiled_c_files"]
        total_c_bytes += value["decompiled_c_bytes"]

    # Write unified TSV and Markdown index.
    all_rows.sort(key=lambda row: (list(ROLES).index(row["image_role"]), int(row["entry"], 16)))
    with (HERE / "ALL-FUNCTIONS.tsv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "image_role",
                "entry",
                "name",
                "body_bytes",
                "body_ranges",
                "thunk",
                "decompile_ok",
                "warning_lines",
                "known_aliases",
                "code_file",
            ],
            delimiter="\t",
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(all_rows)

    md = [
        "# 全固件函数索引",
        "",
        "每一行是 Ghidra 12.2 headless 对固定原厂镜像发现并反编译的一个函数。"
        "`body_bytes` 是该函数体（可含多个范围）的字节数，`C` 链接到该函数生成的 C 伪代码。"
        "`V5:`/`helper:` 标签只对地址完全匹配时显示。",
        "",
    ]
    for role, facts in ROLES.items():
        rows = [row for row in all_rows if row["image_role"] == role]
        md += [
            f"## {facts['title']}（{len(rows)} 个函数）",
            "",
            "| 入口 | Ghidra 名称 | 字节 | thunk | 警告行 | 已知标签 | C |",
            "|---|---|---:|---|---:|---|---|",
        ]
        for row in rows:
            link = f"[C]({row['code_file']})"
            md.append(
                f"| `{row['entry']}` | {row['name']} | {row['body_bytes']} | "
                f"{row['thunk']} | {row['warning_lines']} | "
                f"{row['known_aliases'] or '-'} | {link} |"
            )
        md.append("")
    (HERE / "FUNCTION-INDEX.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    # Prologue audit: show remaining uncovered bytes that look like push
    # prologues but are either data or unseeded copy-source patterns.
    summary = {
        "schema": 1,
        "scope": "Whole readable ORCUS 0.0.1.9 firmware images, including receiver CPUAPP and both CPURADs",
        "tool": "Ghidra 12.2_PUBLIC headless, ARM:LE:32:v8-m, raw BinaryLoader, JDK 25",
        "images": summary_roles,
        "totals": {
            "functions": total_functions,
            "decompiled_functions": total_decompiled,
            "decompiled_c_files": total_c_files,
            "decompiled_c_bytes": total_c_bytes,
            "thunks": total_thunks,
            "instructions": total_instructions,
            "instruction_bytes": total_instruction_bytes,
            "instruction_bytes_outside_functions": total_outside,
            "warning_files": warning_files_total,
            "warning_lines": warning_lines_total,
            "warning_categories": dict(
                sorted(warning_categories_total.items(), key=lambda kv: (-kv[1], kv[0]))
            ),
            "unresolved_code_references": sum(
                value["unresolved_code_references"]
                for value in summary_roles.values()
            ),
            "unassigned_instruction_clusters": sum(
                len(value["unassigned_clusters"])
                for value in summary_roles.values()
            ),
        },
        "known_entry_coverage": {
            "v5_entries": 236,
            "v5_entries_covered_as_function_starts": sum(
                value["v5_entries_covered_as_function_starts"]
                for value in summary_roles.values()
            ),
            "helper_candidates": 268,
            "helper_candidates_covered_as_function_starts": sum(
                value["helper_candidates_covered_as_function_starts"]
                for value in summary_roles.values()
            ),
        },
        "missing_inputs": {
            "mouse_cpuapp": (
                "No separate stock mouse CPUAPP HEX is registered, embedded in the "
                "factory mouse installer, or present in the scanned readable inputs; "
                "only mouse CPURAD is available."
            ),
            "r38_receiver": (
                "No matching published R38 plain image was in the readable inputs; "
                "R38 is a modified experimental receiver variant, outside this stock "
                "0.0.1.9 analysis."
            ),
        },
        "limitations": [
            "Ghidra auto-analysis plus vector/direct-call/pointer/prologue/seed expansion recovered all instructions it disassembled; this is not a formal proof that an unreachable leaf function with no pointer/call/prologue signature does not exist somewhere in unclassified data.",
            "Decompiled C is Ghidra pseudo-C with warnings; some functions contain indirect jumps, unresolved switch recovery, bad-instruction segments, or overlapping globals. It is not original source code and not guaranteed recompilable.",
            "Copy-source and SRAM runtime copies were both seeded where counterparts exist; function starts can therefore be duplicated by design (see copy_counterpart_function_pairs).",
            "No device I/O, flashing, firmware output, or physical timing/ownership validation was performed.",
        ],
        "files": {
            "all_functions_tsv": "ALL-FUNCTIONS.tsv",
            "function_index_md": "FUNCTION-INDEX.md",
            "decompiled_root": "ghidra-output/<role>/functions/",
            "coverage_summaries": [
                f"ghidra-output/{role}/coverage-summary.txt" for role in ROLES
            ],
            "input_provenance": "evidence/input-provenance.json",
        },
    }
    (EVIDENCE / "whole-summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (EVIDENCE / "known-entry-coverage.json").write_text(
        json.dumps(summary["known_entry_coverage"], indent=2) + "\n",
        encoding="utf-8",
    )
    (EVIDENCE / "decompiler-warnings.json").write_text(
        json.dumps(
            {
                "totals": {
                    "warning_files": warning_files_total,
                    "warning_lines": warning_lines_total,
                    "warning_categories": summary["totals"]["warning_categories"],
                },
                "roles": {
                    role: {
                        "warning_files": value["warning_files"],
                        "warning_lines": value["warning_lines"],
                        "warning_categories": value["warning_categories"],
                    }
                    for role, value in summary_roles.items()
                },
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary["totals"], indent=2))
    print(json.dumps(summary["known_entry_coverage"], indent=2))


if __name__ == "__main__":
    main()
