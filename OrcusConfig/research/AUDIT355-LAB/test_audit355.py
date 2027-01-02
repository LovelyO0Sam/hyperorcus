"""AUDIT355 pool-reclaim census (no firmware change).

Disassemble every W293 allocation: nop padding is literal
pool alignment, the single b-to-next (motion_watch) is a
short-branch landing pad whose removal would shift the
block and only create a 2B fragment (max contiguous pool
stays 8B). No equivalent slimming worth a W294.
"""
import os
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
    nops = bnext = selfmov = reextend = 0
    for a in b.allocations:
        addr = int(a['address'], 16)
        ins = list(md.disasm(im.get(addr, a['bytes']), addr))
        for i, x in enumerate(ins):
            nxt = ins[i + 1] if i + 1 < len(ins) else None
            if x.mnemonic == 'nop':
                nops += 1
            if x.mnemonic == 'mov' and ',' in x.op_str and \
                    x.op_str.split(',')[0].strip() == \
                    x.op_str.split(',')[-1].strip():
                selfmov += 1
            if i and x.mnemonic in ('uxth', 'uxtb') and \
                    ins[i - 1].mnemonic in ('ldrh', 'ldrb',
                                            'ldrh.w', 'ldrb.w'):
                reextend += 1
            if x.mnemonic == 'b' and nxt and \
                    x.op_str == '#' + hex(nxt.address):
                bnext += 1
                assert a['name'] == 'motion_watch'
    free = [(x, y - x) for x, y in b.pools if y > x]
    assert (sum(n for _, n in free),
            max(n for _, n in free)) == (33, 8)
    assert selfmov == 0 and reextend == 0 and bnext == 1
    print(f'PASS pool census: {len(b.allocations)} allocations, '
          f'{nops} alignment nops, 1 landing-pad b-next, '
          '0 self-mov, 0 redundant extend; pools 33B/8B, '
          'no reclaim worth W294')


if __name__ == '__main__':
    main()
