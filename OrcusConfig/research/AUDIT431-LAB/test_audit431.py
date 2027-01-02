"""AUDIT431 arm-mode/2byte/quad-label/count/expr guard.

Assembler probe round 6 found more silent or crashing
forms: .2byte label emits zero (AUDIT428 missed it),
.quad/.8byte label aborts the process, .zero negative
segfaults, .align negative raises FPE, .fill negative
count vanishes, data-directive overflow expressions
vanish (.hword 1<<16) or wrap (.quad 1<<64 -> 1,
.fill value 1<<16 -> 0), .arm/.code 32 silently switch
to ARM-state encoding. assemble() rejects all.
Numeric data, .word/.4byte label+-numeric (exact),
.align 2, .balign 4, .fill numeric, .zero 4 and
.thumb encode exactly and stay allowed.
W293 strict build hash unchanged. Toolchain only.
"""
import hashlib
import os
import sys
import tempfile
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))
sys.path.insert(0, str(LAB.parent.parent / 'bin' / 'source'))
os.environ['HYPERORCUS_STRICT_CBZ'] = '1'
from superlamzu.common import assemble
import firmware87

A = 0xE086000
SHIPPED = ('20b82069fd611ab1d58b8db465ccb0307ec5b13a4c'
           '01831f5fb65ec1d7607947')
BAD = [['.2byte target', 'target:', 'nop'],
       ['.2byte 1,label', 'label:', 'nop'],
       ['.quad target', 'target:', 'nop'],
       ['.8byte target', 'target:', 'nop'],
       ['.arm', 'nop'], ['.code 32', 'nop'],
       ['.zero -4'], ['.fill -1,1,0'], ['.align -1', 'nop'],
       ['.space -4'], ['.skip -4'], ['.balign -4', 'nop'],
       ['.hword 1<<16'], ['.short 65535+1'],
       ['.word 0xffffffff+1'], ['.word 1<<32'],
       ['.quad 1<<64'], ['.8byte 1<<64'],
       ['.fill 3,2,1<<16'], ['.byte 1+2']]
OK = {'.2byte 0x1234': bytes.fromhex('3412'),
      '.quad 1': (1).to_bytes(8, 'little'),
      '.word 3': (3).to_bytes(4, 'little'),
      '.fill 3,1,0xaa': b'\xaa' * 3,
      '.zero 4': b'\0' * 4,
      '.thumb\nnop': bytes.fromhex('00bf'),
      '.code 16\nnop': bytes.fromhex('00bf')}


def main():
    for src in BAD:
        try:
            assemble(src, A)
        except ValueError:
            continue
        raise AssertionError(f'silently accepted: {src[0]}')
    print(f'PASS {len(BAD)} arm/2byte/quad/count/expr '
          'forms rejected')
    for src, want in OK.items():
        got = assemble(src.split('\n'), A)
        assert got == want, (src, got.hex(), want.hex())
    # .word/.4byte label+-numeric exact; align forms pad.
    code = assemble(['.word target+4', 'target:', 'nop'], A)
    assert int.from_bytes(code[:4], 'little') == A + 8
    code = assemble(['.4byte target', 'target:', 'nop'], A)
    assert int.from_bytes(code[:4], 'little') == A + 4
    assert assemble(['nop', '.align 2', 'nop'], A) == \
        bytes.fromhex('00bf00bf00bf')
    assert assemble(['.balign 4', 'nop'], A) == \
        bytes.fromhex('00bf')
    print(f'PASS {len(OK) + 4} exact forms still assemble')
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free),
            max(n for _, n in free)) == (33, 8)
    with tempfile.NamedTemporaryFile(
            suffix='.hex', delete=False) as f:
        path = Path(f.name)
    b.write(path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    path.unlink()
    assert digest == SHIPPED, digest
    print('PASS W293 strict build hash unchanged, pools 33B/8B')


if __name__ == '__main__':
    main()
