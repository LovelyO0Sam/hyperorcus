"""Aggregate the 1.10 Ghidra outputs into function indexes and evidence."""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import csv
import hashlib
import json


HERE = Path(__file__).resolve().parent
OUT = HERE / "ghidra-output"
EVIDENCE = HERE / "evidence"

ROLES = {
    "mouse_cpurad": {
        "title": "LAMZU ORCUS H20 8K Mouse CPU RAD",
        "installer_key": "mouse",
        "zip_member": "1.hex",
    },
    "receiver_cpuapp": {
        "title": "LAMZU Crystal 8K Receiver CPUAPP",
        "installer_key": "receiver",
        "zip_member": "1.hex",
    },
    "receiver_cpurad": {
        "title": "LAMZU Crystal 8K Receiver CPU RAD",
        "installer_key": "receiver",
        "zip_member": "2.hex",
    },
}


def warning_category(message: str) -> str:
    message = message.strip()
    patterns = [
        (r"Treating indirect jump as call", "Treating indirect jump as call"),
        (r"Could not recover jumptable", "Could not recover switch/jump table"),
        (r"Globals starting with '_' overlap smaller symbols", "Globals overlap smaller symbols"),
        (r"Do nothing block with infinite loop", "Do-nothing infinite loop block"),
        (r"Control flow encountered bad instruction data", "Bad instruction data in control flow"),
        (r"Bad instruction - Truncating control flow", "Bad instruction truncation"),
        (r"Removing unreachable block", "Removing unreachable block"),
        (r"Type propagation not settling", "Type propagation not settling"),
        (r"Possible PIC construction", "Possible PIC construction"),
        (r"Does not return", "Does not return"),
    ]
    for pattern, label in patterns:
        if pattern in message:
            return label
    return message[:80] or "unknown"


def tsv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def main() -> None:
    extraction = json.loads(
        (EVIDENCE / "extraction.json").read_text(encoding="utf-8")
    )
    extraction_by_role = {
        row["role"]: row
        for package in extraction["packages"].values()
        for row in package["firmware"]
    }
    all_rows = []
    summary_roles = {}
    warning_files_total = 0
    warning_lines_total = 0
    warning_categories_total = Counter()
    total_c_files = 0
    total_c_bytes = 0
    total_functions = 0
    total_thunks = 0
    total_instructions = 0
    total_instruction_bytes = 0
    total_outside = 0
    total_unresolved = 0

    for role, role_info in ROLES.items():
        role_dir = OUT / role
        rows = tsv(role_dir / "functions.tsv")
        expected = set()
        per_entry_warnings = {}
        warning_categories = Counter()
        role_warning_files = 0
        role_warning_lines = 0
        code_bytes = 0
        for row in rows:
            code_path = role_dir / row["code_file"]
            if not code_path.is_file():
                raise SystemExit(f"missing C file: {code_path}")
            expected.add(code_path.name)
            text = code_path.read_text(encoding="utf-8", errors="replace")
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
        actual = {path.name for path in (role_dir / "functions").glob("*.c")}
        stale = sorted(actual - expected)
        if stale:
            for name in stale:
                (role_dir / "functions" / name).unlink()
            actual = {path.name for path in (role_dir / "functions").glob("*.c")}
        if actual != expected:
            raise SystemExit(
                f"{role}: C-file set mismatch missing={sorted(expected-actual)[:5]} "
                f"extra={sorted(actual-expected)[:5]}"
            )
        role_warning_files = role_warning_files
        role_warning_lines = role_warning_lines
        warning_files_total += role_warning_files
        warning_lines_total += role_warning_lines
        total_c_files += len(rows)
        total_c_bytes += code_bytes
        total_functions += len(rows)
        role_thunks = sum(row["thunk"] == "true" for row in rows)
        total_thunks += role_thunks

        coverage_summary = {}
        for line in (role_dir / "coverage-summary.txt").read_text(
            encoding="utf-8"
        ).splitlines():
            key, value = line.split("\t", 1)
            coverage_summary[key] = int(value) if value.isdigit() else value
        instruction_count = int(coverage_summary["instructions"])
        instruction_bytes = int(coverage_summary["instruction_bytes"])
        outside = int(coverage_summary["instruction_bytes_outside_functions"])
        unresolved_count = len(tsv(role_dir / "unresolved-code-references.tsv"))
        total_instructions += instruction_count
        total_instruction_bytes += instruction_bytes
        total_outside += outside
        total_unresolved += unresolved_count

        blocks = tsv(role_dir / "coverage-by-block.tsv")
        unassigned = tsv(role_dir / "unassigned-clusters.tsv")
        image = extraction_by_role[role]
        role_summary = {
            "title": role_info["title"],
            "source_installer": extraction["packages"][role_info["installer_key"]]["installer"]["path"],
            "installer_sha256": extraction["packages"][role_info["installer_key"]]["installer"]["sha256"],
            "zip_member": role_info["zip_member"],
            "hex": image["output"],
            "raw_bin": image["raw_output"],
            "hex_sha256": image["sha256"],
            "hex_bytes": image["plaintext_bytes"],
            "base": image["base"],
            "end_exclusive": image["end_exclusive"],
            "span_bytes": image["span_bytes"],
            "raw_bytes": image["raw_bytes"],
            "functions": len(rows),
            "thunks": role_thunks,
            "decompiled_functions": sum(row["decompile_ok"] == "true" for row in rows),
            "decompile_failures": sum(row["decompile_ok"] != "true" for row in rows),
            "instructions": instruction_count,
            "instruction_bytes": instruction_bytes,
            "instruction_bytes_outside_functions": outside,
            "instruction_bytes_outside_functions_note": (
                "5 data-like instructions (10 bytes) after 0x0e0c30a4; not promoted to a function"
                if role == "receiver_cpurad"
                else ""
            ),
            "unresolved_code_references": unresolved_count,
            "unassigned_clusters": unassigned,
            "decompiled_c_files": len(rows),
            "decompiled_c_bytes": code_bytes,
            "warning_files": role_warning_files,
            "warning_lines": role_warning_lines,
            "warning_categories": dict(
                sorted(warning_categories.items(), key=lambda kv: (-kv[1], kv[0]))
            ),
            "coverage_blocks": [
                {
                    "block": row["block"],
                    "start": row["start"],
                    "end": row["end"],
                    "size": int(row["size"]),
                    "function_body_bytes": int(row["function_body_bytes"]),
                    "instruction_bytes": int(row["instruction_bytes"]),
                    "other_bytes": int(row["other_bytes"]),
                }
                for row in blocks
            ],
        }
        summary_roles[role] = role_summary

        for row in rows:
            all_rows.append(
                {
                    "role": role,
                    "entry": row["entry"],
                    "name": row["name"],
                    "thunk": row["thunk"],
                    "external": row["external"],
                    "body_bytes": row["body_bytes"],
                    "body_ranges": row["body_ranges"],
                    "decompile_ok": row["decompile_ok"],
                    "warning_lines": per_entry_warnings[row["entry"]],
                    "code_file": f"ghidra-output/{role}/{row['code_file']}",
                }
            )

    sorted_rows = sorted(
        all_rows, key=lambda row: (list(ROLES).index(row["role"]), int(row["entry"], 16))
    )
    tsv_columns = [
        "role",
        "entry",
        "name",
        "thunk",
        "external",
        "body_bytes",
        "body_ranges",
        "decompile_ok",
        "warning_lines",
        "code_file",
    ]
    with (HERE / "ALL-FUNCTIONS.tsv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=tsv_columns,
            delimiter="\t",
            lineterminator="\n",
            extrasaction="ignore",
        )
        writer.writeheader()
        writer.writerows(sorted_rows)

    md = [
        "# 1.10 全量函数索引",
        "",
        "每一行是 Ghidra 12.2 headless 对官方 1.10 可读镜像发现的一个函数对象。"
        "`body_bytes` 是函数体的 Ghidra 反汇编覆盖字节数，`C` 链接到对应的伪 C。"
        "少数低层汇编、内嵌数据和指针目标会被 Ghidra 视为带警告的函数对象；"
        "这些对象的计数不代表独立高级功能数。",
        "",
    ]
    for role, info in ROLES.items():
        role_rows = [row for row in sorted_rows if row["role"] == role]
        md.append(f"## {info['title']}（{len(role_rows)} 个函数）")
        md.append("")
        md.append("| 入口 | Ghidra 名称 | 字节 | thunk | 警告行 | C |")
        md.append("|---|---|---:|---|---:|---|")
        for row in role_rows:
            md.append(
                f"| `{row['entry']}` | {row['name']} | {row['body_bytes']} | "
                f"{row['thunk']} | {row['warning_lines']} | "
                f"[C]({row['code_file']}) |"
            )
        md.append("")
    (HERE / "FUNCTION-INDEX.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    summary = {
        "schema": 1,
        "scope": "Official ORCUS H20 8K Mouse / Crystal 8K Receiver 1.10 readable stock images",
        "tool": "Ghidra 12.2_PUBLIC headless, ARM:LE:32:v8-m, raw BinaryLoader, JDK 25",
        "images": summary_roles,
        "totals": {
            "functions": total_functions,
            "thunks": total_thunks,
            "decompiled_c_files": total_c_files,
            "decompiled_c_bytes": total_c_bytes,
            "instructions": total_instructions,
            "instruction_bytes": total_instruction_bytes,
            "instruction_bytes_outside_functions": total_outside,
            "unresolved_code_references": total_unresolved,
            "warning_files": warning_files_total,
            "warning_lines": warning_lines_total,
            "warning_categories": dict(
                sorted(warning_categories_total.items(), key=lambda kv: (-kv[1], kv[0]))
            ),
        },
        "missing_core_inputs": {
            "mouse_cpuapp": (
                "Not present as a separate file in either 1.10 installer, target image set, "
                "or the scanned readable firmware. The 1.10 mouse CPURAD now contains code "
                "which accesses and validates the application-core program area at 0x0E030000."
            )
        },
        "limitations": [
            "Ghidra reports function objects, including some tiny targets and pointer/table artifacts with warnings; count is not a semantic function count.",
            "Decompiled C is Ghidra pseudo-C, not original source and not guaranteed to recompile.",
            "The mouse image was substantially relaid out; function counts match 0.0.1.9 but individual functions were inlined, outlined, shifted, or removed.",
            "No device I/O, firmware flashing, RF capture, or hardware timing validation was performed.",
            "No mouse CPUAPP bytes are available for decompilation; its presence is inferred from the new CPURAD validation logic and separately provided platform notes.",
        ],
        "files": {
            "all_functions_tsv": "ALL-FUNCTIONS.tsv",
            "function_index_md": "FUNCTION-INDEX.md",
            "extraction_evidence": "evidence/extraction.json",
            "decompiler_warnings": "evidence/decompiler-warnings.json",
            "version_diff": "evidence/version-diff.json",
        },
    }
    EVIDENCE.mkdir(exist_ok=True)
    (EVIDENCE / "v110-summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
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
    print(json.dumps(summary["totals"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
