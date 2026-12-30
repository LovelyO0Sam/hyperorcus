"""Static Thumb literal/xref scanner for the ORCUS 0.0.1.9 CPURAD image.
Read-only: parses the Intel HEX, decodes PC-relative literal loads and BL targets,
and correlates them with nRF54H20 peripheral address windows.
"""
from __future__ import annotations
import json
import struct
from collections import defaultdict
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from hexmap import Image

HERE = Path(__file__).resolve().parent

VT = 0x0E067000
PERIPH = {
    'GPIO0/P0': 0x5F938000,
    'GPIO1/P1': 0x5F938200,
    'GPIO2/P2': 0x5F938400,
    'GPIO6/P6': 0x5F938C00,
    'GPIO7/P7': 0x5F938E00,
    'GPIO9/P9': 0x5F939200,
    'GPIOTE130': 0x5F934000,
    'GPIOTE131': 0x5F935000,
    'IPCT130': 0x5F921000,
    'DPPIC130': 0x5F922000,
    'PPIB130': 0x5F923000,
    'PPIB131': 0x5F924000,
    'GRTC': 0x5F99C000,
    'DPPIC132': 0x5F991000,
    'DPPIC133': 0x5F9A1000,
    'TIMER130': 0x5F9A2000,
    'TIMER131': 0x5F9A3000,
    'SPIM130': 0x5F9A5000,
    'DPPIC134': 0x5F9B1000,
    'TIMER132': 0x5F9B2000,
    'TIMER133': 0x5F9B3000,
    'SPIM132': 0x5F9B5000,
    'SPIM133': 0x5F9B6000,
    'SECDOMBELLBOARD': 0x5F099000,
    'SPU130': 0x5F900000,
    'UICR': 0x00FF8000,
}
MD = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
MD.detail = True


def vectors(im: Image) -> list[dict]:
    out = []
    for i in range(0, 512, 4):
        a = VT + i
        v = im.u32(a)
        if v & 1 and im.contains(v & ~1):
            out.append({'irq': i // 4 - 16, 'addr': hex(a), 'handler': hex(v)})
    return out


def literal_pool_scan(im: Image) -> dict:
    """Decode every 4-byte aligned literal inside the image and attribute nearby LDR insns."""
    # Linear Thumb disassembly from VT; capstone resyncs on 16/32-bit boundary automatically
    # but linear sweep over literal pools produces junk; instead use PC-relative LDR encoding.
    blob = im.blob
    hits = defaultdict(list)
    for off in range(0, len(blob) - 3, 2):
        pc = im.base + off
        w = struct.unpack_from('<H', blob, off)[0]
        # LDR (literal) T1: 01001 Rt imm8 ; PC = (Align(PC,4) + imm8*4)
        if (w & 0xF800) == 0x4800:
            rt = (w >> 8) & 7
            imm8 = w & 0xFF
            aligned = (pc + 4) & ~3
            target = aligned + imm8 * 4
            if im.contains(target):
                lit = im.u32(target)
                hits[lit].append({'ldr': hex(pc), 'pool': hex(target), 'rt': rt})
        # LDR.W (literal) T2: 1111 1000 0101 Rt | imm12
        elif (w & 0xFB70) == 0xF850 and off + 4 <= len(blob):
            w2 = struct.unpack_from('<H', blob, off + 2)[0]
            if (w2 & 0x8000) == 0 and (w2 & 0x7000) != 0x7000:
                rt = (w >> 8) & 0xF
                sign = 1 if (w2 & 0x0800) else -1
                imm12 = w2 & 0xFFF
                aligned = (pc + 4) & ~3
                target = aligned + sign * imm12
                if im.contains(target):
                    lit = im.u32(target)
                    hits[lit].append({'ldr': hex(pc), 'pool': hex(target), 'rt': rt, 'wide': True})
    return hits


def peripheral_refs(im: Image) -> dict:
    hits = literal_pool_scan(im)
    out = {}
    for name, base in PERIPH.items():
        sites = []
        for lit, ldrs in hits.items():
            if base <= lit < base + 0x1000:
                for l in ldrs:
                    sites.append({'literal': hex(lit), 'offset': hex(lit - base), **l})
        out[name] = sorted(sites, key=lambda x: int(x['ldr'], 16))
    # also raw aligned literal hits (may be data tables, not LDRs)
    raw = {}
    for name, base in PERIPH.items():
        raw[name] = [hex(a) for a in im.find_u32(base)]
    return {'ldr_references': out, 'aligned_literal_hits': raw}


def main():
    im = Image()
    data = {
        'sha256': im.sha256,
        'vector_table': vectors(im),
        'peripherals': peripheral_refs(im),
    }
    out = HERE / 'evidence' / 'static_scan.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(data, indent=2), encoding='utf8')
    print(f'wrote {out}')


if __name__ == '__main__':
    main()
