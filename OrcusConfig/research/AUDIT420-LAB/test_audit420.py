"""AUDIT420 numeric adr/add-pc truncation guard.

Assembler probe round 3 found a new silent-wrap
class: numeric adr / add rd,pc,#imm are ADR
pseudo-forms in Keystone and wrap the offset
modulo 4096 outside the narrow window (adr
r0,#4096 -> subw r0,pc,#4; adr r0,#6 -> subw
r0,pc,#0xffe; add r0,pc,#100 -> subw r0,pc,
#0xfa0). assemble() now rejects the numeric
forms. Label adr, addw/subw rd,pc,#imm, sub
rd,pc,#imm, ldr [pc,#imm] and add sp,pc,#imm
encode exactly and stay allowed. Other probed
categories (shifts, ssat/usat, bfi/bfc, extend
rotations, ldrd/strd, svc, strex, tbh, pkhtb,
imm12 loads) reject or encode exactly.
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
BAD = ['adr r0,#0', 'adr r0,#100', 'adr r0,#1024',
       'adr r0,#4096', 'adr r0,#6', 'adr r0,#-4',
       'adr.w r0,#100', 'add r0,pc,#100',
       'add r7,pc,#4', 'add lr,pc,#100']
OK = {
    'adr r7,commands\ncommands:\nnop': 'addw r7, pc, #0',
    'addw r0,pc,#100': 'addw r0, pc, #0x64',
    'subw r0,pc,#100': 'subw r0, pc, #0x64',
    'sub r0,pc,#100': 'sub.w r0, pc, #0x64',
    'ldr r0,[pc,#4092]': 'ldr.w r0, [pc, #0xffc]',
    'add sp,pc,#100': 'add.w sp, pc, #0x64',
    'bfi r0,r1,#0,#32': 'bfi r0, r1, #0, #0x20',
    'asr r0,r1,#32': 'asr.w r0, r1, #0x20',
}
REJECTED_BY_KEYSTONE = [
    'lsl r0,r1,#32', 'ssat r0,#33,r1', 'usat r0,#32,r1',
    'bfi r0,r1,#31,#2', 'bfc r0,#16,#17',
    'sxtb r0,r1,ror #12', 'ldrd r0,r1,[r2,#1024]',
    'svc #256', 'strex r0,r1,[r2,#6]',
    'tbh [r0,r1,lsl #2]', 'ldr r0,[r1,#4096]']


def main():
    for s in BAD:
        try:
            assemble([s], A)
        except ValueError:
            continue
        raise AssertionError(f'silently accepted: {s}')
    print(f'PASS {len(BAD)} numeric adr/add-pc forms rejected')
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    for src, needle in OK.items():
        code = assemble([src], A)
        dec = '; '.join(f'{x.mnemonic} {x.op_str}'
                        for x in md.disasm(code, A))
        assert needle in dec, (src, dec)
    print(f'PASS {len(OK)} exact forms still assemble')
    for s in REJECTED_BY_KEYSTONE:
        try:
            assemble([s], A)
        except Exception:
            continue
        raise AssertionError(f'silently accepted: {s}')
    print(f'PASS {len(REJECTED_BY_KEYSTONE)} other probed '
          'forms rejected by Keystone, no new wrap')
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
