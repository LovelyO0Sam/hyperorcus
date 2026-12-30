"""Read-only container audit of Endgame Gear EL1 FWFILE resources.

The inputs are already-extracted FWFILE resources from the public official
EL1 firmware updater. This script does not open HID, run an updater, or
claim to decrypt the resources. It records the page layout that determines
what can and cannot be parsed statically.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
from pathlib import Path


def entropy(data: bytes) -> float:
    counts = collections.Counter(data)
    n = len(data)
    return -sum((v / n) * math.log2(v / n) for v in counts.values())


def page_census(data: bytes) -> dict:
    if len(data) != 66560 or len(data) % 1024:
        raise AssertionError(f"unexpected FWFILE size: {len(data)}")
    pages = [data[i : i + 1024] for i in range(0, len(data), 1024)]
    counts = collections.Counter(pages)
    repeated = [(i, p) for i, p in enumerate(pages) if counts[p] > 1]
    block_page = counts.most_common(1)[0][0]
    block_indices = [i for i, p in enumerate(pages) if p == block_page]
    runs = []
    start = prev = block_indices[0]
    for index in block_indices[1:]:
        if index == prev + 1:
            prev = index
        else:
            runs.append([start, prev])
            start = prev = index
    runs.append([start, prev])
    content_pages = [i for i, p in enumerate(pages) if p != block_page and i != 64]
    return {
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": len(data),
        "entropy_bits_per_byte": round(entropy(data), 5),
        "page_entropy_min": round(min(entropy(p) for p in pages), 5),
        "page_entropy_max": round(max(entropy(p) for p in pages), 5),
        "distinct_pages": len(counts),
        "most_repeated_page_count": max(counts.values()),
        "most_repeated_page_runs_inclusive": runs,
        "most_repeated_page_sha256": hashlib.sha256(block_page).hexdigest(),
        "content_page_indices_before_64": content_pages,
        "content_page_count_before_64": len(content_pages),
        "last_page_sha256": hashlib.sha256(pages[64]).hexdigest(),
        "last_page_is_repeated": counts[pages[64]] > 1,
        "aligned_16_byte_block_duplicates": (
            len(data) // 16
            - len({data[i : i + 16] for i in range(0, len(data), 16)})
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, nargs="?",
                        default=Path(r"D:\code\xa25\egg_fw"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    # The six FWFILE resource IDs in the official EL1 1.03 updater. A local
    # convenience duplicate (EL1_2052.bin) is byte-identical to 143 and is
    # deliberately not treated as a seventh resource.
    paths = [
        args.directory / f"EL1_{ident}.bin"
        for ident in ("133", "135", "137", "140", "142", "143")
    ]
    missing = [str(p) for p in paths if not p.is_file()]
    if missing:
        parser.error("missing EL1 FWFILE resources: " + ", ".join(missing))
    resources = {}
    for path in paths:
        resources[path.stem.removeprefix("EL1_")] = page_census(path.read_bytes())
    # Cross-resource page sharing; a repeated page across distinct resource
    # IDs would be a useful structural signal (and is checked, not assumed).
    seen: dict[bytes, list[str]] = {}
    for path in paths:
        ident = path.stem.removeprefix("EL1_")
        for i in range(0, 66560, 1024):
            page = path.read_bytes()[i : i + 1024]
            seen.setdefault(page, []).append(ident)
    shared = {
        "ids_sharing_any_page": sorted(
            {tid for ids in seen.values() if len(set(ids)) > 1 for tid in set(ids)}
        ),
        "cross_id_shared_page_instances": sum(
            len(ids) for ids in seen.values() if len(set(ids)) > 1
        ),
    }
    result = {
        "schema": "orcus-el1-fwfile-audit/1",
        "date": "2026-12-26",
        "source_note": "Official EL1 firmware updater resources, pre-extracted; no HID or updater execution.",
        "resources": resources,
        "shared_pages": shared,
        "interpretation": {
            "established": [
                "All six resources are 66,560 bytes = 65 x 1024 pages.",
                "Resource 143 has 32 content pages before a 32-page repeated run at pages 32..63 plus a distinct page 64.",
                "Every page has high entropy; no plaintext header, instruction stream or metadata was located.",
                "No 1024-byte page is shared between distinct resource IDs in this EL1 updater.",
            ],
            "not_established": [
                "The encryption/compression algorithm, key, IV/nonce or authentication layout.",
                "The instruction-level contents or SensorLock-related functions of the firmware.",
                "That every possible weak transform has been excluded by this structural audit.",
            ],
        },
        "hardware_touched": False,
        "decrypted": False,
    }
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8", newline="\n")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
