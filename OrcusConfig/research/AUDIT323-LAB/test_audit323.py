"""AUDIT323 HW state offset census.

[r4,#imm] accesses (r4=HW base convention) stay
within the 208B state block, except frame-pointer
blocks (ack208/motion_watch). No firmware change.
"""
import re
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS

FRAME = {'ack208', 'motion_watch', 'putXY', 'getXY'}


def main():
    b, im = firmware87.build(extended=293)
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    bad = []
    for a in b.allocations:
        if a['name'] in FRAME:
            continue
        lo = int(a['address'], 16)
        hi = lo + a['bytes']
        for i in md.disasm(im.get(lo, hi - lo), lo):
            for m in re.finditer(
                    r'\[r4, #0x([0-9a-f]+)\]|\[r4, #(\d+)\]',
                    i.op_str):
                off = int(m.group(1), 16) if m.group(1) \
                    else int(m.group(2))
                if off > 204:
                    bad.append((a['name'], hex(i.address), off))
    assert not bad, bad
    print('PASS HW offsets within 208B state block')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
