"""AUDIT453 immediate-expression/label-offset guard.

Assembler probe round 10: immediate expressions wrap
(mov r0,#1<<32 and #0xffffffff+1 encode #0, #A*16
wraps), adr/ldr label+offset bypasses AUDIT425
verification and wraps far targets, cbz label+offset
bypasses the strict guard, ldr =label+-2^32 wraps
the pool word. assemble() evaluates constant
immediate expressions and range-checks, rejects
label+offset forms and large =label offsets.
Exact expressions and small offsets still assemble.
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
BAD = [['mov r0,#1<<32'], ['mov r0,#0xffffffff+1'],
       ['.set A,0x10000000', 'mov r0,#A*16'],
       ['.set A,5', 'movs r0,#A<<30'],
       ['adr r0,label+4', 'label:', 'nop'],
       ['ldr r0,label+4', 'label:', 'nop'],
       ['cbz r0,label+2', 'nop', 'label:', 'nop'],
       ['ldr r0,=label+0x100000000', 'label:', 'nop'],
       ['ldr r0,=label-0x100000000', 'label:', 'nop']]
OK = {'movs r0,#1+2': bytes.fromhex('0320'),
      'mov r0,#(1<<32)-1': bytes.fromhex('4ff0ff30'),
      'movs r0,#2*3+1': bytes.fromhex('0720'),
      'str r0,[r1,#4*4]': bytes.fromhex('0861')}


def main():
    for src in BAD:
        try:
            assemble(src, A)
        except ValueError:
            continue
        raise AssertionError(f'silently accepted: {src}')
    print(f'PASS {len(BAD)} expr/label-offset forms rejected')
    for src, want in OK.items():
        got = assemble(src.split('\n'), A)
        assert got == want, (src, got.hex(), want.hex())
    code = assemble(['ldr r0,=label+4', 'label:', 'nop'], A)
    assert int.from_bytes(code[4:8], 'little') == A + 6 + 4 - 4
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
