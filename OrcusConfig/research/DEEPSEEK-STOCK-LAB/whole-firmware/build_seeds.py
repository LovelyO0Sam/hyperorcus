"""Prepare raw-image Ghidra inputs, boot-copy blocks and entry seeds."""
from __future__ import annotations

from pathlib import Path
import json
import struct
import sys


HERE = Path(__file__).resolve().parent
LAB = HERE.parent
ORCUS = LAB.parents[1]
sys.path.insert(0, str(ORCUS / "bin" / "source"))
from superlamzu.hexfile import Image  # noqa: E402


IMAGES = {
    "mouse_cpurad": {
        "hex": ORCUS
        / "bin/source/firmware/ORCUS/mouse/DM198_8K_Mouse_54H20_capurad_code_v0.0.1.9_20261018.hex",
        "sha256": "a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed",
        "copies": ((0x0E08A570, 0x23001C58, 0x4D88), (0x0E08F2F8, 0x230069E0, 0x2B98)),
    },
    "receiver_cpuapp": {
        "hex": ORCUS
        / "bin/source/firmware/ORCUS/receiver/DM198_8K_Dongle_54H20_capuapp_code_v0.0.1.9_20261018.hex",
        "sha256": "d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1",
        "copies": (),
    },
    "receiver_cpurad": {
        "hex": ORCUS
        / "bin/source/firmware/ORCUS/receiver/DM198_8K_Dongle_54H20_capurad_code_v0.0.1.9_20261018.hex",
        "sha256": "3c78ed550e27544dda29ad9ac573768f2088fd6fc899fa7114a72496266bf4d3",
        "copies": ((0x0E0C3ABC, 0x230017A0, 0x2240), (0x0E0C5CFC, 0x230039E0, 0x2080)),
    },
}


def u32(data: bytes, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]


def main() -> None:
    inputs = HERE / "inputs"
    seeds_dir = HERE / "seeds"
    seeds_dir.mkdir(parents=True, exist_ok=True)
    seed_sets = {}
    base_catalogue = json.loads(
        (LAB / "evidence/recovery.json").read_text("utf-8")
    )
    helper_catalogue = json.loads(
        (LAB / "evidence/helper-candidates.json").read_text("utf-8")
    )
    for role, facts in IMAGES.items():
        image = Image(facts["hex"])
        raw = inputs / f"{role}.bin"
        raw.write_bytes(image.data)
        addrs = {}

        # Vector table entries: Cortex-M exception vectors use Thumb pointers.
        # The three images all place their vector table at the image base.
        for offset in range(4, min(0x400, len(image.data)), 4):
            value = u32(image.data, offset)
            if not (value & 1):
                continue
            target = value & ~1
            if image.base <= target < image.end:
                addrs[target] = "vector"
        # Entry point from the documented image facts.
        entry = None
        if role != "receiver_cpuapp":
            entry = u32(image.data, 4) & ~1
            addrs[entry] = "reset"
        else:
            # CPUAPP reset vector is at image base+4.
            entry = u32(image.data, 4) & ~1
            addrs[entry] = "reset"

        # Add the 236 V5 entries and 268 supplemental helpers recovered in the
        # first lab pass.  This is a seed set only; Ghidra can find more.
        if role in ("mouse_cpurad", "receiver_cpurad"):
            for row in base_catalogue["functions"]:
                if row["image_role"] == role:
                    addrs[int(row["start"], 16)] = "v5_entry"
            for helper in helper_catalogue["roles"][role]["helpers"]:
                addrs[int(helper["start"], 16)] = "helper_candidate"

        lines = ["# address,reason"]
        for address in sorted(addrs):
            lines.append(f"0x{address:08x},{addrs[address]}")
        (seeds_dir / f"{role}.seeds.csv").write_text(
            "\n".join(lines) + "\n", encoding="utf-8"
        )
        copy_lines = ["# source,destination,size"]
        for source, destination, size in facts["copies"]:
            copy_lines.append(f"0x{source:08x},0x{destination:08x},0x{size:x}")
        (seeds_dir / f"{role}.copies.csv").write_text(
            "\n".join(copy_lines) + "\n", encoding="utf-8"
        )
        seed_sets[role] = {
            "base": hex(image.base),
            "end": hex(image.end),
            "raw_file": raw.as_posix(),
            "seed_file": (seeds_dir / f"{role}.seeds.csv").as_posix(),
            "copies_file": (seeds_dir / f"{role}.copies.csv").as_posix(),
            "seed_count": len(addrs),
            "vector_seed_count": sum(1 for v in addrs.values() if v == "vector"),
            "reset": hex(entry),
        }
        print(role, seed_sets[role])
    (seeds_dir / "images.json").write_text(
        json.dumps(
            {
                "images": {
                    role: {
                        "base": seed_sets[role]["base"],
                        "end": seed_sets[role]["end"],
                        "reset": seed_sets[role]["reset"],
                    }
                    for role in IMAGES
                }
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
