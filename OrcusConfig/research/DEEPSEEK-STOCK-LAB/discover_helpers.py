"""Catalog first-level call-graph helpers outside the frozen V5 236 entries.

These are direct BL targets reached from the 236 ordinary entry bodies.  They
are kept in a separate, supplemental catalogue because a direct helper can be
an RTOS/driver/hardware service and has not automatically been assigned to
V5's ordinary user-facing scope.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
import json

import stocklab
from recover import merge_intervals, write_json, write_text


HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"


def recover_helper(view, disassembler, starts, start):
    ordered = sorted(starts)
    next_start = next((address for address in ordered if address > start), None)
    if next_start is None:
        next_start = min(end for begin, end in view.intervals if begin <= start < end)
    function = disassembler.recover(
        view,
        start,
        next_start,
        f"helper_{start:08x}",
        stop_starts=set(starts),
    )
    if not function.complete:
        region_end = min(end for begin, end in view.intervals if begin <= start < end)
        extended = disassembler.recover(
            view,
            start,
            region_end,
            f"helper_{start:08x}",
            stop_starts=set(starts),
            extended_region=True,
        )
        if extended.complete or len(extended.unresolved) < len(function.unresolved):
            function = extended
    return function


def main() -> None:
    master = stocklab.load_master()
    catalogue = master["catalogue"]
    base_rows = stocklab.recover_all()["functions"]
    views = stocklab.build_views()
    disassembler = stocklab.Disassembler()
    by_role_entries = stocklab.entries_by_role(catalogue)

    result = {
        "schema": 1,
        "scope": (
            "Supplemental first-level direct-call helpers of the 236 V5 entry "
            "roots. Unvetted for user-facing ordinary scope; not added to V5 "
            "entry counts."
        ),
        "source_master_sha256": stocklab.sha256(stocklab.MASTER_DIR / "master.json"),
        "roles": {},
    }
    for role in ("mouse_cpurad", "receiver_cpurad"):
        view = views[role]
        base_starts = {
            int(entry["entry_address"], 16) & ~1
            for entry in by_role_entries[role]
        }
        base_visited = set()
        base_callers = defaultdict(list)
        for row in base_rows:
            if row["image_role"] != role:
                continue
            base_visited |= {int(address, 16) for address in row["addresses"]}
            for call in row["calls"]:
                target = int(call["target"], 16)
                base_callers[target].append(
                    {"caller": row["start"], "call_site": call["site"]}
                )
        candidate_starts = sorted(
            target
            for target in base_callers
            if target not in base_starts
            and target not in base_visited
            and view.is_mapped(target, 2)
        )
        starts = set(base_starts) | set(candidate_starts)
        helpers = []
        for start in candidate_starts:
            function = recover_helper(view, disassembler, starts, start)
            record = function.to_json()
            record["image_role"] = role
            record["callers"] = sorted(
                base_callers[start],
                key=lambda item: (int(item["caller"], 16), int(item["call_site"], 16)),
            )
            helpers.append(record)
        result["roles"][role] = {
            "helper_count": len(helpers),
            "cfg_closed_count": sum(
                1 for helper in helpers if helper["control_flow_complete"]
            ),
            "instruction_count": sum(
                helper["instruction_count"] for helper in helpers
            ),
            "union_helper_footprint_bytes": sum(
                end - begin
                for begin, end in merge_intervals(
                    (int(helper["start"], 16), int(helper["footprint_end"], 16))
                    for helper in helpers
                )
            ),
            "helpers": helpers,
        }

    result["counts"] = {
        "helper_candidates": sum(
            role["helper_count"] for role in result["roles"].values()
        ),
        "cfg_closed": sum(
            role["cfg_closed_count"] for role in result["roles"].values()
        ),
        "instructions": sum(
            role["instruction_count"] for role in result["roles"].values()
        ),
        "by_role": {
            role: value["helper_count"] for role, value in result["roles"].items()
        },
    }

    lines = [
        "# 236 个 V5 入口之外的直接调用 helper 候选",
        "",
        "本表从 V5 的 236 个入口体所执行的直接 `BL/BLX` 目标中提取，"
        "排除 V5 目录已登记地址以及已包含在入口执行体中的地址。"
        "这些目标没有自动并入“普通入口”计数：它们中既有 RTOS、内存和"
        "队列 helper，也可能有驱动/硬件服务，需先做普通范围审查。",
        "",
        f"合计：鼠标 {result['roles']['mouse_cpurad']['helper_count']}，"
        f"接收器 {result['roles']['receiver_cpurad']['helper_count']}；"
        f"CFG 闭合 {result['counts']['cfg_closed']} / "
        f"{result['counts']['helper_candidates']}。",
        "",
        "| 镜像 | helper 入口 | 范围 | 指令 | 表 | 首个调用者（调用点） |",
        "|---|---|---:|---:|---:|---|",
    ]
    for role in ("mouse_cpurad", "receiver_cpurad"):
        for helper in result["roles"][role]["helpers"]:
            caller = helper["callers"][0]
            lines.append(
                f"| {role} | `{helper['start']}` | {helper['span_bytes']} B | "
                f"{helper['instruction_count']} | {len(helper['jump_tables'])} | "
                f"`{caller['caller']}` @ `{caller['call_site']}` |"
            )
    write_text(HERE / "HELPER-CANDIDATES.md", "\n".join(lines) + "\n")
    write_json(EVIDENCE / "helper-candidates.json", result)
    print(
        f"helper candidates: mouse {result['roles']['mouse_cpurad']['helper_count']}, "
        f"receiver {result['roles']['receiver_cpurad']['helper_count']}, "
        f"CFG closed {result['counts']['cfg_closed']}"
    )


if __name__ == "__main__":
    main()
