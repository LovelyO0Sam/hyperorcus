"""Generate deterministic, machine-readable recovery evidence and readable listings.

Run from this directory:
    python -B recover.py

Only the lab directory is written.  Firmware images and V5 are read-only inputs.
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import json

import stocklab


HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"

# Pinned from STOCK-FUNCTION-MAP-MASTER-V5/SHA256SUMS.txt.
MASTER_JSON_SHA256 = "e4666d75e168f876244e579c7b1bdc46ae3414a65d42f561887027f8a75c2da0"

ROLE_TITLES = {
    "mouse_cpurad": "鼠标 CPURAD",
    "receiver_cpurad": "接收器 CPURAD",
}


def sha256_file(path: Path) -> str:
    return stocklab.sha256(path)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def write_json(path: Path, data) -> None:
    write_text(path, json.dumps(data, ensure_ascii=False, indent=2, sort_keys=False) + "\n")


def merge_intervals(intervals):
    merged = []
    for begin, end in sorted(set(intervals)):
        if merged and begin <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((begin, end))
    return merged


def interval_bytes(intervals) -> int:
    return sum(end - begin for begin, end in merge_intervals(intervals))


def source_to_view_address(view: stocklab.ImageView, address: int) -> int:
    """Translate a boot-copy source address back to its virtual address."""
    for source, destination, size in view.copies:
        if source <= address < source + size:
            return destination + address - source
    return address


def describe_scope(scope_type: str) -> str:
    return {
        "complete_trivial_return": "V5: 完整单指令返回",
        "complete_trivial_getter": "V5: 完整三指令 getter",
        "bounded_entry_or_block": "V5: 已声明有限入口/块",
        "localized_entry_without_span": "V5: 已定位入口但无跨度",
        "external_boundary": "V5: 外部服务边界",
    }.get(scope_type, scope_type)


def annotate(result: dict, master: dict, views: dict[str, stocklab.ImageView]) -> dict:
    rows = result["functions"]
    by_key = {
        (row["image_role"], int(row["start"], 16)): row for row in rows
    }
    catalogue = master["catalogue"]
    entry_by_key = {
        (entry["image_role"], int(entry["entry_address"], 16) & ~1): entry
        for entry in catalogue
    }
    role_rows = {
        role: sorted(
            (row for row in rows if row["image_role"] == role),
            key=lambda row: int(row["start"], 16),
        )
        for role in ("mouse_cpurad", "receiver_cpurad")
    }

    # A row shares code with another entry when that entry's start address is
    # one of this row's recovered instruction addresses.
    for role, role_list in role_rows.items():
        for row in role_list:
            visited = set(int(address, 16) for address in row["addresses"])
            row["visits_other_catalogue_entries"] = [
                {
                    "address": other["start"],
                    "alias": other["label"],
                }
                for other in role_list
                if other["start"] != row["start"]
                and int(other["start"], 16) in visited
            ]
            row["contained_in_other_entry_body"] = [
                {
                    "address": other["start"],
                    "alias": other["label"],
                }
                for other in role_list
                if other["start"] != row["start"]
                and int(row["start"], 16)
                in {int(address, 16) for address in other["addresses"]}
            ]

    for role, role_list in role_rows.items():
        view = views[role]
        for row in role_list:
            entry = entry_by_key[(role, int(row["start"], 16))]
            v5_intervals = []
            for interval in entry.get("selected_source_intervals", []):
                begin = int(interval["begin"], 16)
                end = int(interval["end_exclusive"], 16)
                v5_intervals.append(
                    {
                        "begin": hex(begin),
                        "end_exclusive": hex(end),
                        "view_begin": hex(source_to_view_address(view, begin)),
                        "view_end_exclusive": hex(source_to_view_address(view, end)),
                    }
                )
            row["v5_selected_intervals"] = v5_intervals
            if v5_intervals:
                row["v5_declared_span_end"] = hex(
                    max(
                        int(interval["view_end_exclusive"], 16)
                        for interval in v5_intervals
                    )
                )
                row["v5_span_contained_in_recovered_body"] = all(
                    int(row["start"], 16)
                    <= int(interval["view_begin"], 16)
                    < int(interval["view_end_exclusive"], 16)
                    <= int(row["footprint_end"], 16)
                    for interval in v5_intervals
                )
                row["recovered_extends_beyond_v5_span"] = (
                    int(row["footprint_end"], 16)
                    > int(row["v5_declared_span_end"], 16)
                )
            else:
                row["v5_declared_span_end"] = None
                row["v5_span_contained_in_recovered_body"] = None
                row["recovered_extends_beyond_v5_span"] = None

            if entry["scope_type"] == "localized_entry_without_span":
                row["recovery_delta"] = "new_span_was_missing_in_v5"
            elif entry["scope_type"] == "external_boundary":
                row["recovery_delta"] = "boundary_body_statically_extended"
            elif row.get("recovered_extends_beyond_v5_span"):
                row["recovery_delta"] = "bounded_prefix_extended_to_cfg_closure"
            else:
                row["recovery_delta"] = "already_at_equivalent_closure"

            row["cfg_closed_body"] = bool(row.get("control_flow_complete"))
            row["body_vs_catalogue"] = (
                "contains_other_catalogue_entry"
                if row["visits_other_catalogue_entries"]
                else "contained_in_another_entry"
                if row["contained_in_other_entry_body"]
                else "disjoint_entry_root"
            )
            row["catalogue_scope_description"] = describe_scope(entry["scope_type"])

    # The seven V5 spans that are not contained by the CFG-closed footprint are
    # audited explicitly below in v5_span_audit.
    span_audit = []
    for entry in catalogue:
        role = entry["image_role"]
        row = by_key[(role, int(entry["entry_address"], 16) & ~1)]
        for interval in row.get("v5_selected_intervals", []):
            begin = int(interval["view_begin"], 16)
            end = int(interval["view_end_exclusive"], 16)
            if not (
                int(row["start"], 16)
                <= begin
                < end
                <= int(row["footprint_end"], 16)
            ):
                # Find the instruction boundaries immediately around the
                # recovered end, and whether the extra region is owned by a
                # later entry or is a decoded helper.
                later = [
                    other
                    for other in role_rows[role]
                    if int(row["footprint_end"], 16)
                    <= int(other["start"], 16)
                    < end
                ]
                span_audit.append(
                    {
                        "image_role": role,
                        "entry": row["start"],
                        "alias": row["label"],
                        "v5_interval": {
                            "begin": hex(begin),
                            "end_exclusive": hex(end),
                        },
                        "recovered_footprint": {
                            "begin": row["start"],
                            "end_exclusive": row["footprint_end"],
                        },
                        "excess_bytes": end - int(row["footprint_end"], 16),
                        "later_catalogue_entries_inside_v5_interval": [
                            {"address": x["start"], "alias": x["label"]}
                            for x in later
                        ],
                    }
                )

    # Summary numbers.
    scope_counts = Counter(entry["scope_type"] for entry in catalogue)
    delta_counts = Counter(row["recovery_delta"] for row in rows)
    role_stats = {}
    for role, role_list in role_rows.items():
        footprint_intervals = [
            (int(row["start"], 16), int(row["footprint_end"], 16))
            for row in role_list
        ]
        declared_union = []
        for row in role_list:
            for interval in row.get("v5_selected_intervals", []):
                declared_union.append(
                    (
                        int(interval["view_begin"], 16),
                        int(interval["view_end_exclusive"], 16),
                    )
                )
        role_stats[role] = {
            "entries": len(role_list),
            "cfg_closed_entries": sum(
                1 for row in role_list if row.get("cfg_closed_body")
            ),
            "instructions": sum(row["instruction_count"] for row in role_list),
            "instruction_bytes": sum(row["instruction_bytes"] for row in role_list),
            "jump_tables": sum(len(row.get("jump_tables", [])) for row in role_list),
            "union_recovered_footprint_bytes": interval_bytes(footprint_intervals),
            "union_v5_selected_intervals_mapped_bytes": interval_bytes(declared_union),
            "defined_image_bytes": views[role].facts["defined"],
            "v5_selected_interval_union_from_master_readme_mouse_only": (
                13102 if role == "mouse_cpurad" else None
            ),
            "extended_region_entries": [
                {
                    "address": row["start"],
                    "alias": row["label"],
                    "span_bytes": row["span_bytes"],
                }
                for row in role_list
                if row.get("extended_region_search")
            ],
            "shared_code_entries": [
                {
                    "address": row["start"],
                    "alias": row["label"],
                    "visits": row["visits_other_catalogue_entries"],
                }
                for row in role_list
                if row.get("visits_other_catalogue_entries")
            ],
        }

    all_tables = []
    for row in rows:
        for table in row.get("jump_tables", []):
            all_tables.append(
                {
                    "image_role": row["image_role"],
                    "owner_entry": row["start"],
                    "owner_alias": row["label"],
                    **table,
                }
            )
    table_kinds = Counter(table["mnemonic"] for table in all_tables)

    summary = {
        "schema": 1,
        "scope": (
            "Offline static CFG recovery of the 236 V5 ordinary entry roots; "
            "not whole-firmware decompilation; no device I/O or firmware output."
        ),
        "master_v5": {
            "master_json_sha256": result["master_v5"]["master_sha256"],
            "entries": len(catalogue),
            "scope_counts": dict(sorted(scope_counts.items())),
        },
        "counts": {
            "entries": len(rows),
            "static_bytes_available": sum(
                1 for row in rows if row.get("static_bytes_available")
            ),
            "cfg_closed_bodies": sum(1 for row in rows if row.get("cfg_closed_body")),
            "extended_region_entries": sum(
                1 for row in rows if row.get("extended_region_search")
            ),
            "previously_no_span_entries": scope_counts[
                "localized_entry_without_span"
            ],
            "previously_no_span_now_cfg_closed": sum(
                1
                for row in rows
                if row["recovery_delta"] == "new_span_was_missing_in_v5"
                and row.get("cfg_closed_body")
            ),
            "v5_spanned_entries_extending_beyond_selected_span": sum(
                1 for row in rows if row.get("recovered_extends_beyond_v5_span")
            ),
            "recovery_delta_counts": dict(sorted(delta_counts.items())),
            "instructions": sum(row["instruction_count"] for row in rows),
            "instruction_bytes": sum(row["instruction_bytes"] for row in rows),
            "jump_tables": len(all_tables),
            "jump_table_kinds": dict(sorted(table_kinds.items())),
            "v5_span_containment_exceptions": len(span_audit),
            # Each role is a separate firmware address space (in particular the
            # two images both copy code into overlapping SRAM addresses), so
            # byte unions must be computed per image and only then summed.
            "sum_recovered_footprint_bytes_across_images": sum(
                role_stats[role]["union_recovered_footprint_bytes"]
                for role in ("mouse_cpurad", "receiver_cpurad")
            ),
        },
        "roles": role_stats,
        "jump_tables": all_tables,
        "v5_span_audit": sorted(
            span_audit,
            key=lambda item: (item["image_role"], int(item["entry"], 16)),
        ),
        "no_firmware_output": True,
        "no_device_io": True,
        "notes": [
            "Footprint means the closed reachable code extent plus decoded "
            "PC-relative literals and switch-table bytes; it is not a compiler "
            "function-size symbol.",
            "Three entries execute shared code owned by another entry "
            "(0x0e07f212 and 0x0e07f244 inside motion context/queue init; "
            "0x23001a0c inside receiver worker).",
            "V5 selected intervals are scoped evidence, not necessarily disjoint "
            "function lengths. Seven mouse intervals extend past the CFG-closed "
            "footprint into later code/padding and are listed in v5_span_audit.",
            "All 236 entry-root bodies close under the documented stop rules. "
            "This does not mean every helper called from them has been named or "
            "that all 236 have compiler-grade source-level semantics proved.",
        ],
    }

    result["summary"] = summary
    return result


def _direct_branch_target(instruction):
    mnemonic = instruction.mnemonic.lower()
    if mnemonic in ("cbz", "cbnz") and len(instruction.operands) >= 2:
        if instruction.operands[1].type == stocklab.ARM_OP_IMM:
            return instruction.operands[1].imm & ~1
        return None
    if (
        mnemonic not in ("bl", "blx")
        and mnemonic.startswith("b")
        and instruction.operands
        and instruction.operands[0].type == stocklab.ARM_OP_IMM
    ):
        return instruction.operands[0].imm & ~1
    return None


def render_listing(result: dict, role: str, views: dict, labels: dict) -> str:
    disassembler = stocklab.Disassembler()
    view = views[role]
    rows = sorted(
        (row for row in result["functions"] if row["image_role"] == role),
        key=lambda row: int(row["start"], 16),
    )
    lines = [
        f"# {ROLE_TITLES[role]} 完整 CFG 恢复汇编",
        "",
        "本文件由 `recover.py` 生成。每个条目从 V5 原入口根开始，以递归下降"
        "恢复所有可达控制流；`search_limit` 是扫描边界，不代表函数长度，"
        "函数体范围以 `footprint_end` 为准。标签是实验性地址别名，不是原厂符号。",
        "",
        "输入镜像固定 SHA-256：`" + view.facts["sha256"] + "`",
        "",
    ]
    for row in rows:
        start = int(row["start"], 16)
        end = int(row["footprint_end"], 16)
        lines += [
            f"## `{row['start']}` — {row['label']}",
            "",
            f"- V5 类型：{row['catalogue_scope_description']}",
            f"- 恢复状态：`cfg_closed_body={row['cfg_closed_body']}`；"
            f"delta=`{row['recovery_delta']}`；body=`{row['body_vs_catalogue']}`",
            f"- 恢复范围：`{row['start']}`–`{row['footprint_end']}`"
            f"（{row['span_bytes']} B）；search_limit=`{row['limit']}`；"
            f"指令 {row['instruction_count']} 条 / {row['instruction_bytes']} B",
            f"- 调用 {len(row['calls'])} 条；返回点 {len(row['returns'])} 个；"
            f"尾转移 {len(row['tail_targets'])} 条；跳转表 {len(row['jump_tables'])} 个",
        ]
        if len(row["aliases"]) > 1:
            lines.append("- 历史别名：" + "、".join(f"`{x}`" for x in row["aliases"]))
        if row.get("visits_other_catalogue_entries"):
            lines.append(
                "- 共享代码：本入口执行体包含 "
                + "、".join(
                    f"`{item['address']}`"
                    for item in row["visits_other_catalogue_entries"]
                )
            )
        if row.get("contained_in_other_entry_body"):
            lines.append(
                "- 被包含：本入口的起始字节也位于 "
                + "、".join(
                    f"`{item['address']}`"
                    for item in row["contained_in_other_entry_body"]
                )
                + " 的执行体中"
            )
        if row["jump_tables"]:
            lines.append("- 跳转表：")
            for table in row["jump_tables"]:
                lines.append(
                    f"  - `{table['instruction']}` {table['mnemonic']} "
                    f"bound={table['bound']} cases={len(table['cases'])} "
                    f"table=`{table['table_begin']}`–`{table['table_end']}`"
                )
        lines += ["", "```asm"]
        # Decode again to render instructions.  Decoding is deterministic and
        # uses the same reader/hashes as the machine evidence.
        label_addresses = set()
        for address in row["addresses"]:
            instruction = disassembler.one(view, int(address, 16))
            target = _direct_branch_target(instruction)
            if target is not None and int(row["start"], 16) <= target < end:
                label_addresses.add(target)
            if instruction.mnemonic.lower() in ("tbb", "tbh"):
                table = next(
                    (
                        table
                        for table in row["jump_tables"]
                        if table["instruction"] == hex(instruction.address)
                    ),
                    None,
                )
                if table:
                    label_addresses |= {
                        int(case["target"], 16)
                        for case in table["cases"]
                        if int(row["start"], 16)
                        <= int(case["target"], 16)
                        < end
                    }
        for table in row["jump_tables"]:
            if table["mnemonic"] == "ldr pc pointer table":
                label_addresses |= {
                    int(case["target"], 16)
                    for case in table["cases"]
                    if int(row["start"], 16)
                    <= int(case["target"], 16)
                    < end
                }
        ordered = sorted(int(address, 16) for address in row["addresses"])
        for address in ordered:
            if address == start:
                lines.append("; ENTRY")
            elif address in label_addresses:
                lines.append("")
                lines.append(f"; loc_{address:08x}")
            instruction = disassembler.one(view, address)
            suffix = ""
            if instruction.mnemonic.lower() in ("bl", "blx") and instruction.operands:
                operand = instruction.operands[0]
                if operand.type == stocklab.ARM_OP_IMM:
                    target = operand.imm & ~1
                    target_label = labels.get((role, target))
                    suffix = f"    ; -> {target_label or hex(target)}"
            elif _direct_branch_target(instruction) is not None:
                target = _direct_branch_target(instruction)
                target_label = labels.get((role, target))
                suffix = f"    ; -> {target_label or hex(target)}"
            lines.append(
                f"{address:08x}: {instruction.mnemonic:<9} {instruction.op_str}{suffix}"
            )
        lines += ["```", ""]
    return "\n".join(lines) + "\n"


def render_index(result: dict) -> str:
    lines = [
        "# 236 个入口根的恢复索引",
        "",
        "地址是镜像虚拟地址；复制到 SRAM 的入口同时保留来源地址于 JSON。"
        "`跨度` 为本次恢复的 `footprint_end - start`，包含可达指令、"
        "PC 相对字面量和已解析跳转表；不等于原厂符号长度。",
        "",
    ]
    for role in ("mouse_cpurad", "receiver_cpurad"):
        rows = sorted(
            (
                row
                for row in result["functions"]
                if row["image_role"] == role
            ),
            key=lambda row: int(row["start"], 16),
        )
        lines += [
            f"## {ROLE_TITLES[role]}（{len(rows)} 项）",
            "",
            "| 入口 | 别名 | V5 类型 | 恢复跨度 | 指令 | 表 | 相对 V5 | 共享 |",
            "|---|---|---|---:|---:|---:|---|---|",
        ]
        for row in rows:
            shared = "-"
            if row.get("visits_other_catalogue_entries"):
                shared = "含 " + ",".join(
                    item["address"] for item in row["visits_other_catalogue_entries"]
                )
            elif row.get("contained_in_other_entry_body"):
                shared = "位于 " + ",".join(
                    item["address"] for item in row["contained_in_other_entry_body"]
                )
            delta = {
                "new_span_was_missing_in_v5": "新增完整跨度",
                "bounded_prefix_extended_to_cfg_closure": "扩展到 CFG 闭合",
                "boundary_body_statically_extended": "边界体静态扩展",
                "already_at_equivalent_closure": "原跨度已等价",
            }[row["recovery_delta"]]
            lines.append(
                f"| `{row['start']}` | {row['label']} | "
                f"{row['catalogue_scope_type']} | {row['span_bytes']} B | "
                f"{row['instruction_count']} | {len(row['jump_tables'])} | "
                f"{delta} | {shared} |"
            )
        lines.append("")
    return "\n".join(lines) + "\n"


def main() -> None:
    if sha256_file(stocklab.MASTER_DIR / "master.json") != MASTER_JSON_SHA256:
        raise SystemExit("V5 master.json hash mismatch")
    master = stocklab.load_master()
    views = stocklab.build_views()
    result = annotate(stocklab.recover_all(), master, views)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    write_json(EVIDENCE / "recovery.json", result)
    write_json(EVIDENCE / "summary.json", result["summary"])
    write_json(EVIDENCE / "tables.json", result["summary"]["jump_tables"])
    write_json(EVIDENCE / "v5-span-audit.json", result["summary"]["v5_span_audit"])
    write_text(HERE / "FUNCTION-INDEX.md", render_index(result))
    labels = {
        (row["image_role"], int(row["start"], 16)): row["label"]
        for row in result["functions"]
    }
    for role, filename in (
        ("mouse_cpurad", "DISASSEMBLY-MOUSE.md"),
        ("receiver_cpurad", "DISASSEMBLY-RECEIVER.md"),
    ):
        write_text(HERE / filename, render_listing(result, role, views, labels))
    s = result["summary"]
    print(
        "generated: "
        f"{s['counts']['entries']} entries, "
        f"{s['counts']['cfg_closed_bodies']} CFG closed, "
        f"{s['counts']['previously_no_span_entries']} former no-span, "
        f"{s['counts']['instructions']} instructions, "
        f"{s['counts']['jump_tables']} tables, "
        f"{s['counts']['v5_span_containment_exceptions']} V5 span exceptions"
    )


if __name__ == "__main__":
    main()
