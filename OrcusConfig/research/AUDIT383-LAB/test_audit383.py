"""AUDIT383 immediate/bitfield truncation guards.

Keystone silently truncates immediates outside the
32-bit range (movs r0,#0x100000000 -> movs r0,#0,
ldr =0x100000000 pool word wraps to 0) and accepts
ubfx/sbfx with lsb+width>32 (UNPREDICTABLE).
assemble() now rejects both; boundary values and
ordinary forms stay allowed. W293 hex unchanged
(20b82069...). No firmware change.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]
                       / 'bin' / 'source'))
from superlamzu.common import assemble

A = 0xE080000
OK = ['movs r0,#255', 'mov.w r0,#0xffffffff',
      'movs r0,#-1', 'cmp r0,#-2147483648',
      'ldr r0,=0xffffffff\n.ltorg',
      'ldr r0,=-2147483648\n.ltorg',
      'ubfx r0,r1,#31,#1', 'ubfx r0,r1,#0,#32',
      'sbfx r0,r1,#16,#16', 'b #0xe080100',
      'addw r0,r1,#4095', 'ssat r0,#16,r1']
BAD = ['movs r0,#0x100000000', 'movs r0,#4294967296',
       'cmp r0,#-2147483649', 'adds r0,#0x1ffffffff',
       'ldr r0,=0x100000000\n.ltorg',
       'ldr r0,=-2147483649\n.ltorg',
       'ubfx r0,r1,#31,#2', 'sbfx r0,r1,#1,#32',
       'ubfx r0,r1,#32,#1']


def main():
    for s in OK:
        assemble(s, A)
    print(f'PASS {len(OK)} boundary immediates assemble')
    for s in BAD:
        try:
            assemble(s, A)
        except ValueError:
            continue
        raise AssertionError(f'silently accepted: {s}')
    print(f'PASS {len(BAD)} truncating forms rejected')


if __name__ == '__main__':
    main()
