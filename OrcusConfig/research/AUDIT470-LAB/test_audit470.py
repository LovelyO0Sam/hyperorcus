"""AUDIT470 dollar-label/alias-reg/bitfield-expr guard.

Assembler probe round 13: $-containing label
references bypass label guards (adr/cbz/ldr a$b
far wraps/truncates, bl a$b+offset wraps,
ldr =a$b+2^32 wraps pool); adr ip/fp/sl numeric
and label forms bypass adr guards; pop {r13}
is sp-in-list via r13 spelling; ubfx/sbfx hex/
binary/symbol/expression lsb+width>32 encodes
UNPREDICTABLE; post-index expression offsets
wrap modulo 256; float-like immediates (#1.5,
#2e3, #0x1p4, ldr =1.5) encode #0 / drop pool.
assemble() rejects all; exact forms still
assemble. W293 strict hash unchanged. Toolchain
only.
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
BAD = [['adr r0,a$b'] + ['nop'] * 2100 + ['a$b:', 'nop'],
       ['cbz r0,a$b'] + ['nop'] * 80 + ['a$b:', 'nop'],
       ['ldr r0,a$b'] + ['nop'] * 3000 + ['a$b:', 'nop'],
       ['bl a$b+0x1000000', 'a$b:', 'nop'],
       ['cbz r0,a$b+0', 'a$b:', 'nop'],
       ['adr r0,a$b+0', 'a$b:', 'nop'],
       ['ldr r0,=a$b+0x100000000', 'a$b:', 'nop'],
       ['adr ip,#4096'], ['adr fp,#4096'],
       ['adr sl,#4096'], ['adr.w ip,#4096'],
       ['adr ip,far'] + ['nop'] * 2100 + ['far:', 'nop'],
       ['ldr ip,far'] + ['nop'] * 3000 + ['far:', 'nop'],
       ['ldr ip,=0x12345678'] + ['nop'] * 3000 + ['.ltorg'],
       ['pop {r13}'], ['pop {r0,r13}'], ['pop {r13,pc}'],
       ['ubfx r0,r1,#0x10,#0x11'],
       ['sbfx r0,r1,#0x10,#0x11'],
       ['ubfx r0,r1,#0b10000,#0b10001'],
       ['ubfx r0,r1,#8+8,#17'],
       ['ubfx r0,r1,#16,#0x11'],
       ['.set W,17', 'ubfx r0,r1,#16,#W'],
       ['.set VAL,16', 'ubfx r0,r1,#VAL,#17'],
       ['ldr r0,[r1],#200+100'],
       ['ldr r0,[r1],#-200-100'],
       ['ldr r0,[r1],#255+1'],
       ['mov r0,#1.5'], ['mov r0,#1.0'],
       ['add r0,r1,#2e3'], ['mov r0,#0x1p4'],
       ['mov r0,#0x1.8p1'], ['ldr r0,=1.5']]
OK = {'adr r0,a$b\nnop\na$b:\nnop':
      bytes.fromhex('00a000bf00bf'),
      'cbz r0,a$b\nnop\na$b:\nnop':
      bytes.fromhex('00b100bf00bf'),
      'adr ip,far\nfar:\nnop':
      bytes.fromhex('0ff2000c00bf'),
      'ubfx r0,r1,#0x8,#0x8':
      bytes.fromhex('c1f30720'),
      'ldr r0,[r1],#100+100':
      bytes.fromhex('51f8c80b'),
      'pop {r15}': bytes.fromhex('00bd'),
      'mov r0,#5': bytes.fromhex('4ff00500')}


def main():
    for src in BAD:
        try:
            assemble(src, A)
        except ValueError:
            continue
        raise AssertionError(f'silently accepted: {src}')
    print(f'PASS {len(BAD)} round-13 forms rejected')
    for src, want in OK.items():
        got = assemble(src.split('\n'), A)
        assert got == want, (src, got.hex(), want.hex())
    print(f'PASS {len(OK)} exact forms still assemble')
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
