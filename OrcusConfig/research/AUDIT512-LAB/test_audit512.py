"""AUDIT512 probe round 19 (pure audit).

Float/string directives, .reloc/.equiv,
ldm/stm stack aliases (fd/ea/db exact,
fa/ed/ib/da rejected), .syntax/.thumb/.code16
state, .inst forms, pc-destination forms,
cpsie a/f, DSP pc/sp destinations, data
string operands, large zero/fill/space,
self branches. No silent mis-encoding found.
Toolchain unchanged, W293 hash unchanged.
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
OK = {
    '.asciz "ab"': bytes.fromhex('616200'),
    'ldmfd sp!,{r0}': bytes.fromhex('5df8040b'),
    'stmdb r0!,{r1}': bytes.fromhex('40f8041d'),
    '.syntax unified\nmov r0,#5': bytes.fromhex('4ff00500'),
    'subs pc,lr,#4': bytes.fromhex('def3048f'),
    'cpsie f': bytes.fromhex('61b6'),
    'far:\nb far': bytes.fromhex('fee7'),
    'b .': bytes.fromhex('fee7'),
    '.equiv VAL,5\nmov r0,#VAL': bytes.fromhex('4ff00500'),
}
BAD = [
    ['.single 1.5'], ['.double 1.5'], ['.uleb128 300'],
    ['ldmfa sp!,{r0}'], ['ldmib r0!,{r1}'],
    ['.arm', 'mov r0,#5'], ['.inst.n 0xbf00'],
    ['movs pc,lr'], ['sxtb pc,r0'], ['.byte "a"'],
    ['.word .'], ['setend be'],
]


def main():
    for src, want in OK.items():
        got = assemble(src.split('\n'), A)
        assert got == want, (src, got.hex(), want.hex())
    print(f'PASS {len(OK)} exact forms still assemble')
    for src in BAD:
        try:
            d = assemble(src, A)
        except Exception:
            continue
        raise AssertionError(f'accepted {src} {d.hex()}')
    print(f'PASS {len(BAD)} faulting forms rejected')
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
    assert digest == ('20b82069fd611ab1d58b8db465ccb0307ec5'
                      'b13a4c01831f5fb65ec1d7607947'), digest
    print('PASS W293 hash unchanged pools 33B/8B')


if __name__ == '__main__':
    main()
