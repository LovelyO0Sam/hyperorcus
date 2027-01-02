"""AUDIT425 adr/ldr label truncation guard.

Assembler probe round 4 (label forms): cbz label
already strict-guarded (AUDIT301), beq/b/bl label
widen exactly, but adr label beyond imm12 wraps
modulo 4096 (adr +6000 -> addw #1904, adr -4092
-> subw #0) and ldr/ldrb label beyond PC range
returns wrong register/offset bytes. assemble()
now rejects store label forms and verifies
each adr/ldr label target (and ldr register)
via a bl-label variant
re-assembly. In-range adr label (narrow/wide,
forward/backward) still assembles exact.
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


def fwd(insn, dist):
    return [insn] + ['nop'] * ((dist - 2) // 2) + \
        ['target:', 'nop']


def back(insn, dist):
    return ['target:'] + ['nop'] * (dist // 2) + [insn]


BAD = [
    fwd('adr r0,target', 6000),
    fwd('adr r0,target', 20000),
    back('adr r0,target', 4092),
    back('adr r0,target', 6000),
    fwd('ldr r0,target', 6000),
    fwd('ldrb r0,target', 6000),
    ['str r0,pool', 'pool:', '.word 0'],
]
OK = [
    fwd('adr r0,target', 100),
    fwd('adr r0,target', 1024),
    fwd('adr r0,target', 4096),
    back('adr r0,target', 100),
    back('adr r0,target', 1024),
    ['adr r7,commands', 'nop', 'commands:',
     '.byte 1,2,3'],
    fwd('beq target', 4096),
    back('beq target', 6000),
    back('bl target', 6000),
    ['ldr r0,=0x11223344', '.ltorg'],
    ['ldr r0,pool', 'pool:', '.word 0x11223344'],
    fwd('ldr r0,target', 100),
]


def main():
    for src in BAD:
        try:
            assemble(src, A)
        except ValueError:
            continue
        raise AssertionError(f'silently accepted: {src[0]}')
    print(f'PASS {len(BAD)} adr/ldr label wrap forms rejected')
    for src in OK:
        assemble(src, A)
    print(f'PASS {len(OK)} in-range label forms assemble')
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
