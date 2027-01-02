"""AUDIT351 absolute-branch / directive truncation guards.

Keystone silently mis-encodes absolute conditional branches
once they widen past the narrow +-254 range (beq #abs and
beq.w #abs both land wrong; label form is correct),
truncates cbz/cbnz #abs to +126, wraps bl/blx #abs beyond
+-16MiB, drops out-of-range .hword/.short/.word values to
zero bytes (shifting every later label), and truncates
.fill values. assemble() now verifies every absolute
branch target (keyed by mnemonic) and directive range.
Guard only rejects; emitted bytes never change.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]
                       / 'bin' / 'source'))
from superlamzu.common import assemble

A = 0xe080000
OK = ['bl #0xe07f348', 'b.w #0xe07f348', 'b #0xe080100',
      'beq #0xe080020', 'bne #0xe07ffe0', 'cbz r0,#0xe080080',
      'cbnz r2,#0xe080010', 'blx #0xe080100',
      '.hword 0xf3ef,0x8310', '.byte 1,255', '.word -1',
      '.fill 4,1,255', 'beq far\n.space 300\nfar: bx lr',
      'b far\n.space 3000\nfar: bx lr']
BAD = ['beq #0xe080100', 'beq.w #0xe080100', 'bhs #0xe080100',
       'beq #0xe07ff00', 'cbz r0,#0xe080100',
       'cbnz r0,#0xe07ff00', 'bl #0x2000000', 'blx #0x2000000',
       'blx #0xe080101', '.hword 65536', '.hword -32769',
       '.short 65536', '.word 4294967296', '.fill 4,1,256']


def main():
    for s in OK:
        assemble(s, A)
    print(f'PASS {len(OK)} in-range forms assemble')
    for s in BAD:
        try:
            assemble(s, A)
        except ValueError:
            continue
        raise AssertionError(f'silently accepted: {s}')
    print(f'PASS {len(BAD)} silent-truncation forms rejected')


if __name__ == '__main__':
    main()
