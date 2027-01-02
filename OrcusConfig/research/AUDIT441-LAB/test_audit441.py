"""AUDIT441 symbol-value/rept/err/section guard.

Assembler probe round 8: symbol values bypass the
AUDIT383 immediate range guard (.set VAL,0x100000000
then mov r0,#VAL encodes #0, .word VAL vanishes,
1<<32 RHS truncates), .rept negative emits the body
once and huge counts hang, .err/.error are silently
ignored, .bss/.comm/.lcomm section switches are
ignored while following bytes still emit.
assemble() rejects all; in-range numeric/label
symbol values and bounded .rept encode exactly.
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
BAD = [['.set VAL,0x100000000', 'mov r0,#VAL'],
       ['VAL = 0x100000000', 'mov r0,#VAL'],
       ['.set VAL,1<<32', 'mov r0,#VAL'],
       ['.set VAL,0x100000000', '.word VAL'],
       ['.rept -1', 'nop', '.endr'],
       ['.rept 100000000', 'nop', '.endr'],
       ['.err', 'nop'], ['.error "x"', 'nop'],
       ['.bss', 'nop'], ['.comm foo,4', 'nop'],
       ['.lcomm foo,4', 'nop']]
OK = {'.set VAL,5\nmovs r0,#VAL': bytes.fromhex('0520'),
      '.rept 3\nnop\n.endr': bytes.fromhex('00bf' * 3),
      '.set VAL,-1\nmov r0,#VAL': bytes.fromhex('4ff0ff30')}


def main():
    for src in BAD:
        try:
            assemble(src, A)
        except ValueError:
            continue
        raise AssertionError(f'silently accepted: {src[0]}')
    print(f'PASS {len(BAD)} symbol/rept/err/section '
          'forms rejected')
    for src, want in OK.items():
        got = assemble(src.split('\n'), A)
        assert got == want, (src, got.hex(), want.hex())
    code = assemble(['.set VAL,target', '.word VAL',
                     'target:', 'nop'], A)
    assert int.from_bytes(code[:4], 'little') == A + 4
    print(f'PASS {len(OK) + 1} exact forms still assemble')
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
