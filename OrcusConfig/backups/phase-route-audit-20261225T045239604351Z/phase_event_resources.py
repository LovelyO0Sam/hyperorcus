"""Image-pinned, offline native resource audit. Never opens HID or writes HEX.

Native allocator runs in emulated RAM; no peripheral register is touched.
The listed masks are startup *software* states, NOT current secure ownership,
live free channels, physical routing proof, or a permission to configure them.
"""
import hashlib
import json
import sys
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parent
PROFILES = {
    "mouse": (0x23006BEC, 0x0E07B06C, 0x0E07B078),
    "receiver_cpurad": (0x23003B4C, 0x0E0B9EB0, 0x0E0B9EBC),
}
PERIPHERALS = {
    "GPIO0": 0x5F938000, "GPIOTE130": 0x5F934000,
    "DPPIC130": 0x5F922000, "DPPIC132": 0x5F991000,
    "DPPIC134": 0x5F9B1000, "GRTC": 0x5F99C000,
    "GRTC_SYSCOUNTER": 0x5F99C770, "TIMER130": 0x5F9A2000,
    "TIMER131": 0x5F9A3000, "TIMER132": 0x5F9B2000,
    "TIMER133": 0x5F9B3000, "TIMER020": 0x53028000,
}


def run():
    sys.path.insert(0, str(ROOT / "bin" / "source"))
    from ORCUS import build, receiver, sensor, target
    from superlamzu.hexfile import Image
    from superlamzu.emulation import Arm
    from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
    if target.RELEASE != "ZERO-beta10":
        raise ValueError("Native addresses must be audited for the new profile")
    manifest = json.loads((ROOT / "release/beta10/installers.json").read_text(encoding="utf8"))
    result = {}
    for role, layout in (("mouse", sensor.LAYOUT), ("receiver_cpurad", receiver.LAYOUT)):
        path = build.OUTPUT / build.FILENAMES[role]
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != manifest["firmware"][role]["sha256"]:
            raise ValueError("Native image does not match verified beta10")
        image = Image(path)
        blob = image.get(image.base, image.end-image.base)
        literals = {}
        for name, address in PERIPHERALS.items():
            needle = struct.pack("<I", address)
            literals[name] = [hex(image.base+i) for i in range(0, len(blob)-3, 4)
                              if blob[i:i+4] == needle]
        free, allocator, init = PROFILES[role]
        accesses = []
        with Arm(image, layout=layout) as cpu:
            cpu.add_hook(UC_HOOK_MEM_READ | UC_HOOK_MEM_WRITE,
                         lambda u, a, p, z, v, data: accesses.append((p,z)),
                         begin=0x40000000, end=0x5FFFFFFF)
            assert cpu.u32(free) == 0xE080
            dst = 0x23020000
            sequence = []
            for expected in (15, 14, 13, 7):
                assert cpu.run(allocator, dst) == 0xBAD0000
                assert cpu.byte(dst) == expected
                sequence.append(expected)
            assert cpu.u32(free) == 0
            cpu.put32(dst, 0xA5A5A5A5)
            assert cpu.run(allocator, dst) == 0xBAD0002
            assert cpu.u32(dst) == 0xA5A5A5A5
            assert not accesses
            facts = dict(image_sha256=digest, aligned_pointer_hits=literals,
                         allocator=hex(allocator), initializer=hex(init),
                         startup_software_mask="0xe080", mask_address=hex(free),
                         emulated_allocation_order=sequence, exhaustion_rejected=True,
                         live_channel_availability_verified=False)
            if role == "mouse":
                bases = {"GPIOTE130": 0x5F934000, "GRTC": 0x5F99C000,
                         "TIMER130": 0x5F9A2000, "TIMER131": 0x5F9A3000,
                         "TIMER132": 0x5F9B2000, "TIMER133": 0x5F9B3000,
                         "TIMER020": 0x53028000}
                records = {}
                for name, addr in bases.items():
                    ptr = cpu.run(0x0E07C8DC, addr)
                    if ptr:
                        fields = [image.u32(ptr+i) for i in range(0, 24, 4)]
                        records[name] = dict(record=hex(ptr),
                            controller_base=hex(fields[0]), software_mask_address=hex(fields[1]),
                            startup_mask=hex(cpu.u32(fields[1])),
                            raw_other_fields=[hex(v) for v in fields[2:]])
                    else:
                        records[name] = None
                assert records["GPIOTE130"]["controller_base"] == "0x5f922000"
                assert records["GRTC"]["controller_base"] == "0x5f991000"
                assert records["TIMER132"]["controller_base"] == "0x5f9b1000"
                assert records["TIMER130"] is None and records["TIMER131"] is None
                assert not accesses
                facts["native_domain_lookup"] = records
                facts["domain_lookup_entry"] = "0xe07c8dc"
            result[role] = facts
    return {"evidence": "image-pinned offline emulation; no hardware register access",
            "per_device": result, "live_resources_verified": False,
            "frame_clock_verified": False, "no_firmware_output": True}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))