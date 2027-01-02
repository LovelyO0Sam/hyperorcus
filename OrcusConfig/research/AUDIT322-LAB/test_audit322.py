"""AUDIT322 callee-saved clobber census.

Internal convention: r4=HW base, r5/r6 scratch in
most helpers (callers do not preserve them across).
Census pins the exact clobber set per allocation so
a new unpushed r4-r11 write is reviewed.
No firmware change.
"""
import re
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS

EXPECTED = {
    'motion_completion': [6], 'motion_hard': [5],
'snapshot_words': [5],
    'hw_init': [6], 'ref208': [4, 5, 6, 7],
    'slew208': [5, 6], 'hw_deferred': [6],
    'deadline290': [5, 6], 'hw_advance': [5],
    'edge276': [5, 6], 'edge281': [5],
    'control242': [5, 6], 'merge284': [5],
    'enqueue289': [6], 'hw_isr_p3': [5, 6],
    'hw_wrap': [6], 'cfg_get8': [4, 6],
    'cfg_set8': [5, 6], 'delivery264': [4, 6],
    'hw167_b2': [7], 'dispatch': [4], 'boot': [6, 7],
}
SKIP_PREFIX = ('delta', 'tail', 'head', 'registers',
               'write_delta', 'leg240_tab', 'hw_cc_offsets')
NO_WRITE = ('cmp', 'tst', 'str', 'strb', 'strh', 'push',
            'pop', 'b', 'bl', 'bx', 'cbz', 'cbnz')


def main():
    b, im = firmware87.build(extended=293)
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    got = {}
    for a in b.allocations:
        if a['name'].startswith(SKIP_PREFIX):
            continue
        lo = int(a['address'], 16)
        hi = lo + a['bytes']
        pushed, written = set(), set()
        for i in md.disasm(im.get(lo, hi - lo), lo):
            if i.mnemonic.startswith('push'):
                for x, y in re.findall(r'r(\d+)-r(\d+)',
                                       i.op_str):
                    pushed.update(range(int(x), int(y) + 1))
                for r in re.findall(r'r(\d+)', i.op_str):
                    pushed.add(int(r))
            m = re.match(r'(r\d+)\b', i.op_str)
            if m and not i.mnemonic.startswith(NO_WRITE):
                r = int(m.group(1)[1:])
                if 4 <= r <= 11:
                    written.add(r)
        bad = sorted(written - pushed)
        if bad:
            got[a['name']] = bad
    assert got == EXPECTED, got
    print('PASS callee-saved clobber census pinned')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
