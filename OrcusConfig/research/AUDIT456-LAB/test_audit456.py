"""AUDIT456 label-prefix/0b/=expr/alias/A-profile guard.

Assembler probe round 11: label prefix, semicolon
separator and block comment bypass every
line-anchored guard (adr wrap, swp garbage, cbz
truncation, .arm switch, .hword vanish); 0b
literals wrap past 32 bits; =expressions
vanish/wrap the pool word; bl/blx label+offset
wraps; symbol redefinition defeats expression
checks; ip/fp/sl aliases defeat duplicate-list
and writeback guards; ldrd/strd writeback-
base-in-pair and strex(d) rd-overlap encode
(non-consecutive pairs are shipped practice); A-profile/
coprocessor/VFP-double/NEON forms encode but
fault on the M-class target. assemble() rejects
all; exact forms still assemble. W293 strict
build hash unchanged. Toolchain only.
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
BAD = [['x: adr r0,#4096'], ['x: swp r0,r1,[r2]'],
       ['x: cbz r0,far'] + ['nop'] * 80 + ['far:', 'nop'],
       ['nop; adr r0,#4096'], ['/*c*/ adr r0,#4096'],
       ['x: .arm', 'mov r0,#1'], ['x: .hword 0x12345', 'nop'],
       ['mov r0,#0b1' + '0' * 32], ['ldr r0,=1<<32'],
       ['ldr r0,=0xffffffff+1'],
       ['.set A,0x10000000', 'ldr r0,=A*16'],
       ['bl far+0x1000000', 'far:', 'nop'],
       ['blx far+4', 'far:', 'nop'],
       ['.set A,0xffffffff', 'mov r0,#A+1', '.set A,0'],
       ['push {r12,ip}'], ['ldr r12,[ip,#4]!'],
       ['ldr ip,[r12,#4]!'],
       ['ldrd r0,r1,[r0,#8]!'], ['strd r0,r1,[r1,#8]!'],
       ['strex r0,r0,[r1]'], ['strex r0,r1,[r0]'],
       ['strexd r0,r1,r3,[r4]'], ['ldrexd r0,r2,[r3]'],
       ['setend be'], ['rfe sp!'], ['hvc #0'],
       ['mrc p15,0,r0,c1,c0,0'], ['vadd.f64 d0,d1,d2'],
       ['vpush {d0}'], ['vadd.i8 q0,q1,q2'],
       ['vldr d0,[r0]']]
OK = {'x:\nnop': bytes.fromhex('00bf'),
      '.ascii "a;b"\nnop': bytes.fromhex('613b6200bf'),
      'movs r0,#0b1010': bytes.fromhex('0a20'),
      'ldrd r0,r1,[r2]': bytes.fromhex('d2e90001'),
      'ldrd r1,r2,[r3]': bytes.fromhex('d3e90012'),
      'strex r0,r1,[r2]': bytes.fromhex('42e80010'),
      'vpush {s0}': bytes.fromhex('2ded010a'),
      'vadd.f32 s0,s1,s2': bytes.fromhex('30ee810a'),
      'push {fp,lr}': bytes.fromhex('2de90048')}


def main():
    for src in BAD:
        try:
            assemble(src, A)
        except ValueError:
            continue
        raise AssertionError(f'silently accepted: {src}')
    print(f'PASS {len(BAD)} round-11 forms rejected')
    for src, want in OK.items():
        got = assemble(src.split('\n'), A)
        assert got == want, (src, got.hex(), want.hex())
    assert len(assemble(['bl far', 'far:', 'nop'], A)) == 6
    assemble(['ldr r0,=far+4', 'far:', 'nop'], A)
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
