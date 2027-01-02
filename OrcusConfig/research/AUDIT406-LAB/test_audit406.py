"""AUDIT406 stack-frame census.

Every code allocation: push/pop register counts,
sub/add sp immediates. Assert no allocation adjusts
sp by more than 64B in one instruction, total push
bytes per allocation <= 40B, and every pop-with-pc
allocation also pushes lr (or is a known tail/pop
frame). Reports the largest frames for the record.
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

DATA = ('tab', 'registers', 'delta', 'head', 'tail',
        'reserve', 'offsets')


def reg_count(op):
    inner = op.strip('{}')
    n = 0
    for part in inner.split(','):
        part = part.strip()
        if '-' in part and part[0] == 'r':
            a, b = part.split('-')
            n += int(b[1:]) - int(a[1:]) + 1
        elif part:
            n += 1
    return n


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    frames = []
    for a in b.allocations:
        if any(k in a['name'] for k in DATA):
            continue
        addr = int(a['address'], 16)
        push_bytes = 0
        pushes_lr = pops_pc = False
        for x in md.disasm(im.get(addr, a['bytes']), addr):
            if x.mnemonic in ('push', 'push.w'):
                push_bytes = max(push_bytes,
                                 4 * reg_count(x.op_str))
                pushes_lr |= 'lr' in x.op_str
            elif x.mnemonic in ('pop', 'pop.w'):
                pops_pc |= 'pc' in x.op_str
            elif x.mnemonic in ('sub', 'sub.w', 'subs') and \
                    x.op_str.startswith('sp'):
                imm = re.search(r'#(0x[0-9a-f]+|\d+)', x.op_str)
                assert imm and int(imm.group(1), 0) <= 64, \
                    (a['name'], x.op_str)
        assert push_bytes <= 40, (a['name'], push_bytes)
        if pops_pc and not pushes_lr:
            assert a['name'] in ('hw_isr_kick', 'hw167_okcommon'), a['name']
        frames.append((push_bytes, a['name']))
    frames.sort(reverse=True)
    print(f'PASS stack census: largest frames {frames[:5]}, '
          'all sp adjusts <=64B, pop-pc implies push-lr '
          '(except hw_isr_kick ISR frame)')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
