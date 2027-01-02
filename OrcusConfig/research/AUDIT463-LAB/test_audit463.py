"""AUDIT463 dot-label/dot-n/IT-cond/macro-arg guard.

Assembler probe round 12: .L/$ label prefixes and
.L references bypass label-prefix/cbz/adr guards;
.n suffix and IT condition suffixes bypass
adr/swp/writeback/stm/ldrd/strex/A-profile
guards; space/plus/paren immediates and ubfx/
post-index #+ wrap; parameterized .macro/.irp
substitution defeats textual guards; .equiv
symbols bypass symbol guards (redefinition
first-wins); .inst vanishes; .p2alignw fill
truncates, .p2alignl crashes, 3-arg .align
max-skip skips alignment; .cpu/.arch switch to
ARM encoding, .fpu enables NEON; pop/ldm sp in
list and long-multiply rdlo==rdhi UNPREDICTABLE.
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
BAD = [['.L1: adr r0,#4096'], ['x$: adr r0,#4096'],
       ['cbz r0,.Lfar'] + ['nop'] * 80 + ['.Lfar:', 'nop'],
       ['adr r0,.Lfar'] + ['nop'] * 2100 + ['.Lfar:', 'nop'],
       ['b .Lfar+0x1000000', '.Lfar:', 'nop'],
       ['adr.n r0,#4096'], ['swp.n r0,r1,[r2]'],
       ['ldr.n r0,[r0,#4]!'], ['stm.n r0!,{r0}'],
       ['ldrd.n r0,r1,[r0,#8]!'], ['strex.n r0,r0,[r1]'],
       ['vadd.n.f64 d0,d1,d2'],
       ['adr.n r0,far'] + ['nop'] * 2100 + ['far:', 'nop'],
       ['it eq', 'adreq r0,#4096'],
       ['it eq', 'swpeq r0,r1,[r2]'],
       ['it eq', 'ldreq r0,[r0,#4]!'],
       ['it eq', 'stmeq r0!,{r0}'],
       ['it eq', 'strdeq r0,r1,[r0,#8]!'],
       ['mov r0,# 0x100000000'], ['ldr r0,= 0x100000000'],
       ['mov r0,#+0x100000000'], ['mov r0,#(0x100000000)'],
       ['ubfx r0,r1,# 16,# 17'], ['ubfx r0,r1,#+16,#+17'],
       ['ldr r0,[r1],# 256'], ['ldr r0,[r1],#+256'],
       ['.macro M x', 'mov r0,#\\x', '.endm', 'M 0x100000000'],
       ['.irp x,0x100000000', 'mov r0,#\\x', '.endr'],
       ['.equiv VAL,0xffffffff', 'mov r0,#VAL+1'],
       ['.equiv VAL,0x100000000', 'mov r0,#VAL'],
       ['.equiv VAL,1', '.equiv VAL,2', 'mov r0,#VAL'],
       ['.inst 0xbf00', 'nop'], ['.inst.w 0xf000f800'],
       ['nop', '.p2alignw 2,0x12345', 'nop'],
       ['nop', '.p2alignl 2,0x12345678', 'nop'],
       ['nop', '.align 2,0xaa,1', 'nop'],
       ['.cpu cortex-a9', 'mov r0,#1'],
       ['.arch armv7-a', 'mov r0,#1'],
       ['.fpu neon', 'nop'],
       ['pop {sp}'], ['pop {r0,sp}'],
       ['smlal r0,r0,r1,r2'], ['smull r0,r0,r1,r2'],
       ['umlal r1,r1,r2,r3']]
OK = {'.L1:\nnop': bytes.fromhex('00bf'),
      'x$:\nnop': bytes.fromhex('00bf'),
      'mov r0,# 5': bytes.fromhex('4ff00500'),
      'mov r0,#+5': bytes.fromhex('4ff00500'),
      'ubfx r0,r1,#+4,#+4': bytes.fromhex('c1f30310'),
      'ldr r0,[r1],#+4': bytes.fromhex('51f8040b'),
      '.macro M\nnop\n.endm\nM': bytes.fromhex('00bf'),
      '.equiv VAL,5\nmov r0,#VAL': bytes.fromhex('4ff00500'),
      'smlal r0,r1,r2,r3': bytes.fromhex('c2fb0301'),
      'pop {r0,lr}': bytes.fromhex('bde80140'),
      'push.n {r0}': bytes.fromhex('01b4'),
      'it eq\nmoveq r0,#80': bytes.fromhex('08bf5020')}


def main():
    for src in BAD:
        try:
            assemble(src, A)
        except ValueError:
            continue
        raise AssertionError(f'silently accepted: {src}')
    print(f'PASS {len(BAD)} round-12 forms rejected')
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
