"""AUDIT437 text/incbin/leb128/octal/align-fill guard.

Assembler probe round 7: .text segfaults Keystone,
.uleb128/.sleb128 label abort the process (huge
values hang), .incbin/.include silently emit
nothing, leading-zero literals are octal (#010
encodes 8), .align/.balign fill truncates to a byte. assemble() rejects all.
.data, .global, .thumb_func, in-range fills and
plain decimal/hex literals encode exactly.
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
BAD = [['.text', 'nop'], ['.incbin "/etc/hostname"'],
       ['.include "/etc/hostname"'],
       ['.uleb128 label', 'label:', 'nop'],
       ['.sleb128 label', 'label:', 'nop'],
       ['.uleb128 300'], ['movs r0,#010'], ['.byte 010'],
       ['ldr r0,[r1,#010]'], ['movs r0,#08'],
       ['nop', '.align 2,0x12345678', 'nop'],
       ['nop', '.align 2,0xbf00', 'nop'],
       ['nop', '.balign 4,0x1234', 'nop'],
       ['nop', '.align 2,-1', 'nop']]
OK = {'.data\n.word 1': (1).to_bytes(4, 'little'),
      '.global foo\nfoo:\nnop': bytes.fromhex('00bf'),
      '.thumb_func\nfoo:\nnop': bytes.fromhex('00bf'),
      'movs r0,#10': bytes.fromhex('0a20'),
      'movs r0,#0x10': bytes.fromhex('1020'),
      '.byte 0,10': bytes([0, 10])}


def main():
    for src in BAD:
        try:
            assemble(src, A)
        except ValueError:
            continue
        raise AssertionError(f'silently accepted: {src[0]}')
    print(f'PASS {len(BAD)} text/incbin/leb128/octal/'
          'align-fill forms rejected')
    for src, want in OK.items():
        got = assemble(src.split('\n'), A)
        assert got == want, (src, got.hex(), want.hex())
    assert assemble(['nop', '.align 2,0xbf', 'nop'], A) == \
        bytes.fromhex('00bfbfbf00bf')
    assert assemble(['nop', '.balign 4,0xaa', 'nop'], A) == \
        bytes.fromhex('00bfaaaa00bf')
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
