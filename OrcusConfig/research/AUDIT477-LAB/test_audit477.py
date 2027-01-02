"""AUDIT477 comment/dotted-label/cond-adr/far-pool guard.

Assembler probe round 14: trailing // or @ comment
after a label operand bypasses $-anchored
verification (adr/cbz/ldr far wrap/truncate/wrong
register, ldr =value far pool); dotted labels
(a.b far, a.b: prefix, .set a.b huge) and
parenthesized labels (adr r0,(far)) bypass label
guards; cond-suffix adr/ldr label and ldreq
=value far forms bypass verification; ldr
=label/=expression far pool loads wrong register;
branch absolute expressions (beq/cbz #abs+4)
mis-encode; comparison/logical immediate
expressions wrap operands (#(1<<32)==0); hex-count
.fill/.space/.skip/.align fills and fill
expressions truncate; .altmacro %-substitution
defeats guards. assemble() rejects all; exact
forms (incl. trailing comments, dotted/paren/
cond near labels, =label near pool, hex fills,
string/char literals with // and @) still
assemble byte-identical. W293 hash unchanged.
Toolchain only.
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
BAD = [['adr r0,far // x'] + ['nop'] * 2100 + ['far:', 'nop'],
       ['adr r0,far @ x'] + ['nop'] * 2100 + ['far:', 'nop'],
       ['cbz r0,far // x'] + ['nop'] * 80 + ['far:', 'nop'],
       ['ldr r0,far // x'] + ['nop'] * 3000 + ['far:', 'nop'],
       ['ldr r0,=0x12345678 // x'] + ['nop'] * 3000 + ['.ltorg'],
       ['adr r0,a.b'] + ['nop'] * 2100 + ['a.b:', 'nop'],
       ['cbz r0,a.b'] + ['nop'] * 80 + ['a.b:', 'nop'],
       ['ldr r0,a.b'] + ['nop'] * 3000 + ['a.b:', 'nop'],
       ['a.b: adr r0,#4096'],
       ['bl a.b+0x1000000', 'a.b:', 'nop'],
       ['ldr r0,=a.b+0x100000000', 'a.b:', 'nop'],
       ['.set a.b,0x100000000', 'mov r0,#a.b'],
       ['.set a.b,0xffffffff', 'mov r0,#a.b+1'],
       ['adr r0,(far)'] + ['nop'] * 2100 + ['far:', 'nop'],
       ['cbz r0,(far)'] + ['nop'] * 80 + ['far:', 'nop'],
       ['ldr r0,(far)'] + ['nop'] * 3000 + ['far:', 'nop'],
       ['bl (far+0x1000000)', 'far:', 'nop'],
       ['adr r0,(far+0)', 'far:', 'nop'],
       ['it eq', 'adreq r0,far'] + ['nop'] * 2100 + ['far:', 'nop'],
       ['it eq', 'ldreq r0,far'] + ['nop'] * 3000 + ['far:', 'nop'],
       ['it eq', 'ldreq r0,=0x12345678'] + ['nop'] * 3000
       + ['.ltorg'],
       ['ldr r0,=near'] + ['nop'] * 3000 + ['.ltorg', 'near:', 'nop'],
       ['ldr r0,=1+2'] + ['nop'] * 3000 + ['.ltorg'],
       ['beq #0xe086100+4'], ['cbz r0,#0xe086100+4'],
       ['bl #0xe086000+0x1000000'],
       ['mov r0,#(1<<32)==0'], ['mov r0,#1<2'],
       ['mov r0,#1&&0'], ['mov r0,#!0'],
       ['.fill 0x4,1,0x123'], ['.fill 4,0x1,0x123'],
       ['.space 0x4,0x1234'], ['.skip 0x4,0x1234'],
       ['nop', '.balign 0x4,0x1234'],
       ['nop', '.align 0x2,0x1234'],
       ['nop', '.align 2,0x12+0x1234'],
       ['nop', '.balign 4,0x12+0x1234'],
       ['.altmacro', 'mov r0,#5']]
OK = {'adr r0,far // x\nfar:\nnop':
      bytes.fromhex('0ff2000000bf'),
      'adr r0,a.b\na.b:\nnop': bytes.fromhex('0ff2000000bf'),
      'cbz r0,(far)\nfar:\nnop': bytes.fromhex('00bf00bf'),
      'it eq\nadreq r0,far\nfar:\nnop':
      bytes.fromhex('08bf00a000bf'),
      'it eq\nldreq r0,far\nfar:\nnop':
      bytes.fromhex('08bf004800bf'),
      'ldr r0,=near\nnear:\nnop':
      bytes.fromhex('004800bf0260080e'),
      'ldr r12,=near\nnear:\nnop':
      bytes.fromhex('dff804c000bf00bf0460080e'),
      '.fill 0x4,0x1,0x12': bytes.fromhex('12121212'),
      '.space 0x4,0x12': bytes.fromhex('12121212'),
      'nop\n.balign 0x4,0x12': bytes.fromhex('00bf1212'),
      '.ascii "x@y//z"': bytes.fromhex('7840792f2f7a'),
      "mov r0,#'@'": bytes.fromhex('4ff04000'),
      'mov r0,#1<<5': bytes.fromhex('4ff02000'),
      'ldr r0,[r1,#4]!': bytes.fromhex('51f8040f'),
      '.noaltmacro\nmov r0,#5': bytes.fromhex('4ff00500'),
      'far: // x\nnop\nb far': bytes.fromhex('00bffde7')}


def main():
    for src in BAD:
        try:
            assemble(src, A)
        except ValueError:
            continue
        raise AssertionError(f'silently accepted: {src}')
    print(f'PASS {len(BAD)} round-14 forms rejected')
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
