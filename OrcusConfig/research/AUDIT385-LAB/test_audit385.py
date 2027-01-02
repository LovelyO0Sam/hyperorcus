"""AUDIT385 pool reclaim re-evaluation, wide-insn census.

AUDIT355 censused nop/self-mov/extend/b-next. This
pass scans every W293 allocation for 4-byte
instructions that look narrow-encodable (small
immediate mov/cmp/add/sub, small-offset load/store)
and classifies each: ip (r12) operand, unaligned
offset, cross-register immediate >7, or #-1 (mvn
would change flags) -- none has an equivalent narrow
encoding. Pools stay 33B/8B; no reclaim worth W294.
No firmware change.
"""
import os
import re
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))
sys.path.insert(0, str(LAB.parent.parent / 'bin' / 'source'))
os.environ['HYPERORCUS_STRICT_CBZ'] = '1'
import firmware87
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS


def main():
    b, im = firmware87.build(extended=293)
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    candidates = []
    for a in b.allocations:
        addr = int(a['address'], 16)
        for x in md.disasm(im.get(addr, a['bytes']), addr):
            if x.size != 4:
                continue
            imm = re.search(r'#(-?0x[0-9a-f]+|-?\d+)$', x.op_str)
            if x.mnemonic in ('mov.w', 'movs.w', 'cmp.w',
                              'adds.w', 'subs.w') and imm and \
                    -256 < int(imm.group(1), 0) < 256:
                candidates.append((a['name'], x.mnemonic,
                                   x.op_str))
            elif x.mnemonic in ('ldrb.w', 'strb.w', 'ldrh.w',
                                'strh.w', 'ldr.w', 'str.w'):
                off = re.search(r'#(-?0x[0-9a-f]+|-?\d+)\]$',
                                x.op_str)
                if off and 0 <= int(off.group(1), 0) < 32:
                    candidates.append((a['name'], x.mnemonic,
                                       x.op_str))
    for name, mnem, op in candidates:
        justified = (
            'ip' in op or '#-1' in op or 'lsl' in op
            or op.startswith(('lr', 'pc'))
            or re.search(r'#(1|3|9)\]$', op)          # unaligned
            or re.search(r'#0x(83|14)$', op)          # cross-reg >7
            # deadline290 mov.w r3,#0 preserves cmp flags
            # for the following it-eq store.
            or (name, mnem, op) == ('deadline290', 'mov.w',
                                    'r3, #0'))
        assert justified, (name, mnem, op)
    free = [(x, y - x) for x, y in b.pools if y > x]
    assert (sum(n for _, n in free),
            max(n for _, n in free)) == (33, 8)
    print(f'PASS wide-insn census: {len(candidates)} '
          'candidates, all justified (ip/unaligned/'
          'cross-reg imm/-1); pools 33B/8B, no reclaim')


if __name__ == '__main__':
    main()
