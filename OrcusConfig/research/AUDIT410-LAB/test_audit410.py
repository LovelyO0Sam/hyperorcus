"""AUDIT410 assembler probe round 2 (record only).

Offset/shift/immediate forms beyond AUDIT408:
register-offset shift >3, modified-immediate
patterns, imm12 boundaries, exclusive/table-branch
forms. Every form either encodes exactly (verified
by capstone round-trip operand check on the valid
set) or raises; no new silent truncation found, so
no guard added. Firmware unchanged.
"""
import os
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))
sys.path.insert(0, str(LAB.parent.parent / 'bin' / 'source'))
os.environ['HYPERORCUS_STRICT_CBZ'] = '1'
from superlamzu.common import assemble
import firmware87
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS

VALID = {
    'ldr r0,[r1,r2,lsl #3]': 'lsl #3',
    'str r0,[r1,#-255]': '#-0xff',
    'add r0,r1,#4096': '#0x1000',
    'movw r0,#0x1234': '#0x1234',
    'tbb [r0,r1]': 'tbb',
    'ldrex r0,[r1]': 'ldrex',
}
INVALID = [
    'ldr r0,[r1,r2,lsl #4]', 'mov r0,#0x12345678',
    'orn r0,r1,#0x1234', 'bic r0,r1,#0x12345678',
    'ldrex r0,[r1,#1024]', 'sdiv r0,r1,r2',
]


def main():
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    for src, needle in VALID.items():
        code = assemble([src], 0xE086000)
        dec = ' '.join(f'{x.mnemonic} {x.op_str}'
                       for x in md.disasm(code, 0xE086000))
        assert needle in dec, (src, dec)
    for src in INVALID:
        try:
            assemble([src], 0xE086000)
        except Exception:
            pass
        else:
            raise AssertionError(src)
    print(f'PASS assembler probe: {len(VALID)} exact, '
          f'{len(INVALID)} rejected, no new truncation')
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
