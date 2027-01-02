"""Prepare 1.10 raw images, initial seeds, and boot-copy mappings for Ghidra."""
from __future__ import annotations

from pathlib import Path
import argparse
import hashlib
import json
import struct
import sys


HERE = Path(__file__).resolve().parent
ORCUS = HERE.parents[2]
INPUTS = HERE / "inputs"
SEEDS = HERE / "seeds"

ROLES = {
    "mouse_cpurad": {
        "hex": "mouse_cpurad.hex",
        "sha256": "1fc5cfc8803edb9d79aa001f13b43ff52ffb90067386a07d0c4fd5468a972244",
        "base": 0x0E067000,
        "end": 0x0E091F94,
        # New 1.10 copy sources are +0xF0 from the 0.0.1.9 addresses.
        "copies": (
            (0x0E08A660, 0x23001C58, 0x4D88),
            (0x0E08F3E8, 0x230069E0, 0x2B98),
        ),
    },
    "receiver_cpuapp": {
        "hex": "receiver_cpuapp.hex",
        "sha256": "d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1",
        "base": 0x0E03A800,
        "end": 0x0E045044,
        "copies": (),
    },
    "receiver_cpurad": {
        "hex": "receiver_cpurad.hex",
        "sha256": "c174d9113ed525d817dd82282fb9d02282babfd1f259f374b8f1df4ff6e9b53a",
        "base": 0x0E0B1000,
        "end": 0x0E0C7D84,
        "copies": (
            (0x0E0C3ABC, 0x230017A0, 0x2240),
            (0x0E0C5CFC, 0x230039E0, 0x2080),
        ),
    },
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--reset-seeds",
        action="store_true",
        help="overwrite existing seed CSV files with vector/reset roots",
    )
    args = parser.parse_args()

    sys.path.insert(0, str(ORCUS / "bin" / "source"))
    from superlamzu.hexfile import Image  # noqa: E402

    SEEDS.mkdir(parents=True, exist_ok=True)
    image_rows = {}
    for role, facts in ROLES.items():
        hex_path = INPUTS / facts["hex"]
        raw_path = INPUTS / facts["hex"].replace(".hex", ".bin")
        image = Image(hex_path)
        digest = sha256(hex_path.read_bytes())
        if digest != facts["sha256"]:
            raise ValueError(f"{role}: 1.10 source HEX SHA mismatch")
        if (image.base, image.end) != (facts["base"], facts["end"]):
            raise ValueError(f"{role}: address range mismatch")
        if image.data != raw_path.read_bytes():
            raise ValueError(f"{role}: raw BIN does not match HEX")
        for source, _destination, size in facts["copies"]:
            if not (image.base <= source and source + size <= image.end):
                raise ValueError(f"{role}: boot-copy source outside image")

        seed_path = SEEDS / f"{role}.seeds.csv"
        if args.reset_seeds or not seed_path.is_file():
            addresses = {}
            # The vector table occupies the first 0x400 bytes; all exception
            # handlers use Thumb pointers into the image or its boot-copy blocks.
            mapped = [(image.base, image.end)] + [
                (destination, destination + size)
                for _source, destination, size in facts["copies"]
            ]
            for offset in range(4, min(0x400, len(image.data)), 4):
                value = struct.unpack_from("<I", image.data, offset)[0]
                if not (value & 1):
                    continue
                target = value & ~1
                if any(begin <= target < end for begin, end in mapped):
                    addresses[target] = "vector"
            reset = struct.unpack_from("<I", image.data, 4)[0] & ~1
            addresses[reset] = "reset"
            lines = ["# address,reason"]
            for address in sorted(addresses):
                lines.append(f"0x{address:08x},{addresses[address]}")
            seed_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

        copy_lines = ["# source,destination,size"]
        for source, destination, size in facts["copies"]:
            copy_lines.append(f"0x{source:08x},0x{destination:08x},0x{size:x}")
        (SEEDS / f"{role}.copies.csv").write_text(
            "\n".join(copy_lines) + "\n", encoding="utf-8"
        )
        image_rows[role] = {
            "hex": hex_path.relative_to(HERE).as_posix(),
            "bin": raw_path.relative_to(HERE).as_posix(),
            "sha256": digest,
            "hex_bytes": hex_path.stat().st_size,
            "base": hex(image.base),
            "end": hex(image.end),
            "span_bytes": image.end - image.base,
            "raw_bytes": len(image.data),
            "copies": [
                {"source": hex(source), "destination": hex(destination), "size": hex(size)}
                for source, destination, size in facts["copies"]
            ],
            "seed_count": sum(
                1
                for line in seed_path.read_text(encoding="utf-8").splitlines()
                if line.strip() and not line.startswith("#")
            ),
        }
        print(role, image_rows[role])
    (SEEDS / "images.json").write_text(
        json.dumps({"images": image_rows}, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
