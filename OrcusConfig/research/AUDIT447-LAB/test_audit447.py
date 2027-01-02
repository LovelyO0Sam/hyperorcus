"""AUDIT447 space-fill/balignw/float/location/shift0/
symbol-expr/writeback guard.

Assembler probe round 9: .space/.skip fill truncates
to a byte, .balignw fill truncates to 16 bits and
.balignl aborts, .float/.double overflow to inf,
`. = .+N` zero-fills (odd N misaligns), lsr/asr/ror
#0 drops the shift, symbol expressions wrap/vanish
(#VAL+1, .word VAL+big, =VAL+1, .word label+-2^32),
writeback base==destination is UNPREDICTABLE yet
encodes. assemble() rejects all; in-range forms,
lsl #0, .ascii/.macro/.if encode exactly.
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
BAD = [['.space 4,0x1234'], ['.skip 4,0x100'],
       ['.space 4,-1'], ['nop', '.balignw 4,0x12345', 'nop'],
       ['nop', '.balignl 4,0x12345678', 'nop'],
       ['.float 1e40'], ['.double 1e400'], ['.single 1.5'],
       ['. = .+4', 'nop'], ['. = .+1', 'nop'],
       ['movs r0,r1,lsr #0'], ['add r0,r1,r2,asr #0'],
       ['mov r0,r1,ror #0'],
       ['.set VAL,0xffffffff', 'mov r0,#VAL+1'],
       ['.set VAL,0xffffff00', '.word VAL+0x200'],
       ['.set VAL,0xffffffff', 'ldr r0,=VAL+1'],
       ['.word label+0x100000000', 'label:', 'nop'],
       ['.word label-0x100000000', 'label:', 'nop'],
       ['ldr r0,[r0,#4]!'], ['ldr r0,[r0],#4'],
       ['str r0,[r0,#4]!'], ['stmia r0!,{r0,r1}'],
       ['stmdb sp!,{r0,sp}']]
OK = {'.space 4,0xab': bytes.fromhex('abababab'),
      '.skip 2,0': bytes.fromhex('0000'),
      'movs r0,r1,lsl #0': bytes.fromhex('0800'),
      '.ascii "hi"': b'hi',
      '.set VAL,5\nmovs r0,#VAL+1': bytes.fromhex('0620'),
      '.set VAL,5\n.word VAL+1': bytes.fromhex('06000000'),
      'stmia r6!,{r0-r3}': bytes.fromhex('0fc6'),
      'str r0,[r0],#4': bytes.fromhex('40f8040b')}


def main():
    for src in BAD:
        try:
            assemble(src, A)
        except ValueError:
            continue
        raise AssertionError(f'silently accepted: {src}')
    print(f'PASS {len(BAD)} probe-round-9 forms rejected')
    for src, want in OK.items():
        got = assemble(src.split('\n'), A)
        assert got == want, (src, got.hex(), want.hex())
    code = assemble(['.macro M', 'nop', '.endm', 'M'], A)
    assert code == bytes.fromhex('00bf')
    code = assemble(['.word label+4', 'label:', 'nop'], A)
    assert int.from_bytes(code[:4], 'little') == A + 8
    print(f'PASS {len(OK) + 2} exact forms still assemble')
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
