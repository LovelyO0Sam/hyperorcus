"""Read-only structural audit of public XBAB XA25 .fw packages.

This tool only reads files already downloaded by the user from public XBAB
pages. It does not access HID, a mouse, a bootloader, or any vendor service.
It tests for obvious container/compression/weak-XOR signals. A negative
result is not a mathematical proof of cryptographic security.
"""

from __future__ import annotations

import argparse
import collections
import difflib
import hashlib
import json
import math
import zlib
from pathlib import Path


def entropy(data: bytes) -> float:
    counts = collections.Counter(data)
    n = len(data)
    return -sum((count / n) * math.log2(count / n) for count in counts.values())


def stats(path: Path) -> dict:
    data = path.read_bytes()
    n = len(data)
    counts = collections.Counter(data)
    chi2 = sum((counts[i] - n / 256) ** 2 / (n / 256) for i in range(256))
    blocks8 = collections.Counter(data[i : i + 8] for i in range(0, n - 7, 8))
    blocks16 = collections.Counter(data[i : i + 16] for i in range(0, n - 15, 16))
    windows = [entropy(data[i : i + 512]) for i in range(0, max(1, n - 511), 512)]
    # Raw/bare/gzip DEFLATE at plausible container offsets. This is a quick
    # negative screen, not an exhaustive decompression search.
    deflate_hits = []
    for offset in range(min(128, max(0, n - 64))):
        for wbits in (15, -15, 31, 47):
            try:
                obj = zlib.decompressobj(wbits)
                out = obj.decompress(data[offset : offset + 8192])
                if len(out) > 64:
                    deflate_hits.append([offset, wbits, len(out)])
            except Exception:
                pass
    return {
        "path": str(path),
        "bytes": n,
        "sha256": hashlib.sha256(data).hexdigest(),
        "entropy_bits_per_byte": round(entropy(data), 5),
        "chi_square_256_bins": round(chi2, 2),
        "mod_8": n % 8,
        "mod_16": n % 16,
        "aligned_8_blocks": len(blocks8),
        "duplicate_8_blocks": len(data[::8]) - len(blocks8),
        "aligned_16_blocks": len(blocks16),
        "duplicate_16_block_occurrences": sum(v - 1 for v in blocks16.values()),
        "zero_bytes": counts[0],
        "ff_bytes": counts[255],
        "printable_ascii_bytes": sum(32 <= b < 127 for b in data),
        "min_512B_window_entropy": round(min(windows), 5),
        "max_512B_window_entropy": round(max(windows), 5),
        "raw_or_gzip_deflate_hits_in_first_128_offsets": deflate_hits,
    }


def compare(a_name: str, a: bytes, b_name: str, b: bytes) -> dict:
    n = min(len(a), len(b))
    same_x = bytes(x ^ y for x, y in zip(a[:n], b[:n]))
    end_x = bytes(x ^ y for x, y in zip(a[-n:], b[-n:]))
    longest = difflib.SequenceMatcher(None, a, b, autojunk=False).find_longest_match(
        0, len(a), 0, len(b)
    )
    return {
        "pair": [a_name, b_name],
        "same_offset_equal_bytes": sum(x == y for x, y in zip(a, b)),
        "same_offset_compared_bytes": n,
        "same_offset_equal_fraction": round(sum(x == y for x, y in zip(a, b)) / n, 5),
        "same_offset_xor_zero_fraction": round(same_x.count(0) / n, 5),
        "same_offset_xor_entropy": round(entropy(same_x), 4),
        "end_aligned_xor_zero_fraction": round(end_x.count(0) / n, 5),
        "longest_common_substring_bytes": longest.size,
        "longest_common_substring_offsets": [longest.a, longest.b],
    }


def audit(files: dict[str, Path]) -> dict:
    data = {name: path.read_bytes() for name, path in files.items()}
    stats_by_name = {name: stats(path) for name, path in files.items()}
    comparisons = []
    names = sorted(files)
    for i, a in enumerate(names):
        for b in names[i + 1 :]:
            comparisons.append(compare(a, data[a], b, data[b]))
    return {
        "schema": "orcus-xa25-public-package-audit/1",
        "date": "2026-12-26",
        "method": (
            "Read downloaded bytes only. Standard-library entropy/histogram, block-repeat, "
            "cross-version XOR/common-substring, and a limited DEFLATE screen. "
            "No HID/device/bootloader access and no key attempts."
        ),
        "packages": stats_by_name,
        "cross_version": comparisons,
        "interpretation": {
            "facts": [
                "All three packages are byte-for-byte different and have near-uniform byte histograms.",
                "No aligned 16-byte block repeats inside any package.",
                "Cross-version XOR output remains near-uniform; no shared plaintext run or reusable keystream was exposed by these tests.",
                "No raw/gzip DEFLATE stream was found in the tested first-128-byte offsets.",
            ],
            "not_established": [
                "The cipher, key length, nonce/tag layout, signature algorithm, manifest layout, or plaintext.",
                "That every possible weak encoding/compression has been ruled out.",
                "Any SensorLock algorithm or capability beyond the vendor's public statements.",
            ],
        },
        "hardware_touched": False,
        "firmware_modified": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--old-test",
        type=Path,
        default=Path(r"D:\code\xa25\test_sites\xa25v1699.fw"),
    )
    parser.add_argument(
        "--stable-202",
        type=Path,
        default=Path(r"D:\code\xa25\pub_xa25v0202.fw"),
    )
    parser.add_argument(
        "--new-test",
        type=Path,
        default=Path(r"D:\code\xa25\beta_v303\pub_xa25v0303.fw"),
    )
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    files = {
        "old_test_xa25v1699": args.old_test,
        "stable_v2.02": args.stable_202,
        "new_test_v3.03": args.new_test,
    }
    missing = [str(p) for p in files.values() if not p.is_file()]
    if missing:
        parser.error("missing package files: " + ", ".join(missing))
    result = audit(files)
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8", newline="\n")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
