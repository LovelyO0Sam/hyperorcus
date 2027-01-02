"""AUDIT428 swp/lower16/data-label guard.

Assembler probe round 5: swp/swpb (ARM-state only)
encode as unrelated Thumb bytes, .byte/.hword/
.short with a label operand emit zero, and
#:lower16:/#:upper16: immediates emit zero.
assemble() rejects all three. .word label (exact
address), numeric data directives incl. hex,
it/ite, DSP forms, ldrex/strex byte/half and
ldm/stm lists encode exactly and stay allowed.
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
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, \
    CS_MODE_MCLASS

A = 0xE086000
SHIPPED = ('20b82069fd611ab1d58b8db465ccb0307ec5b13a4c'
           '01831f5fb65ec1d7607947')
BAD = [['swp r0,r1,[r2]'], ['swpb r0,r1,[r2]'],
       ['.hword target', 'target:', 'nop'],
       ['.byte 1,label', 'label:', 'nop'],
       ['.short target', 'target:', 'nop'],
       ['movw r0,#:lower16:target', 'target:', 'nop'],
       ['movt r0,#:upper16:target', 'target:', 'nop']]
OK = {
    '.hword 0xf3ef,0x8c10': None,
    '.byte 0xaa,1': None,
    'it eq\nmoveq r0,r1': 'it eq',
    'smlal r0,r1,r2,r3': 'smlal r0, r1, r2, r3',
    'ldrexb r0,[r1]': 'ldrexb r0, [r1]',
    'qadd16 r0,r1,r2': 'qadd16 r0, r1, r2',
    'push {r4-r7,lr}': 'push {r4, r5, r6, r7, lr}',
}


def main():
    for src in BAD:
        try:
            assemble(src, A)
        except ValueError:
            continue
        raise AssertionError(f'silently accepted: {src[0]}')
    print(f'PASS {len(BAD)} swp/lower16/data-label forms '
          'rejected')
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    for src, needle in OK.items():
        code = assemble([src], A)
        if needle:
            dec = '; '.join(f'{x.mnemonic} {x.op_str}'
                            for x in md.disasm(code, A))
            assert needle in dec, (src, dec)
    # .word label exact address.
    code = assemble(['.word target', 'target:', 'nop'], A)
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
