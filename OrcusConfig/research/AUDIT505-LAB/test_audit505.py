"""AUDIT505 probe round 18 (pure audit).

~230 forms probed: IT four-instruction
patterns (all 8 t/e combos encode exact --
initial truncation suspicion disproven by
raw encoding check), char/binary literals,
exclusive byte/half/double, vmrs/vmsr/fmstat,
vcmp/vabs/vneg/vsqrt, conditional forms of
hint/dsb/svc/vpush/pop/bx/bl/ldrex/strex/
pld/pli, literal-pool =label/=expr, .L/$/dot
labels, sp arithmetic, coprocessor-2 and
VFP-double forms, local numeric labels.
No silent mis-encoding found: exact forms
assemble byte-identical, faulting forms are
rejected by existing guards or Keystone.
Toolchain unchanged, W293 hash unchanged.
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
OK = {
    'itttt eq\nmoveq r0,#1\nmoveq r1,#2\nmoveq r2,#3\nmoveq r3,#4':
        bytes.fromhex('01bf0120022103220423'),
    'iteee eq\nmoveq r0,#1\nmovne r1,#2\nmovne r2,#3\nmovne r3,#4':
        bytes.fromhex('0fbf0120022103220423'),
    "mov r0,#'a'": bytes.fromhex('4ff06100'),
    'mov r0,#0b101': bytes.fromhex('4ff00500'),
    'ldrexd r0,r1,[r2]': bytes.fromhex('d2e87f01'),
    'vmrs apsr_nzcv,fpscr': bytes.fromhex('f1ee10fa'),
    'vcmp.f32 s0,s1': bytes.fromhex('b4ee600a'),
    'ldr r0,=far\nfar:\nnop':
        bytes.fromhex('004800bf0260080e'),
    'b .Lfar\n.Lfar:\nnop': bytes.fromhex('ffe700bf'),
    'add sp,sp,#512': bytes.fromhex('0df5007d'),
}
BAD = [
    ['mov r0,#010'], ['cbz pc,far', 'far:', 'nop'],
    ['b 1f', 'nop', '1:', 'nop'],
    ['movw r0,#:lower16:0x12345678'],
    ['vpush {d0}'], ['cdp2 p14,0,c0,c1,c2,0'],
    ['mrc p15,0,pc,c1,c0,0'], ['push {sp}'],
    ['pop {sp}'], ['.word $'], ['mov pc,#0'],
    ['vcvtt.f32.s32 s0,s1'],
]


def main():
    for src, want in OK.items():
        got = assemble(src.split('\n'), A)
        assert got == want, (src, got.hex(), want.hex())
    print(f'PASS {len(OK)} exact forms still assemble')
    for src in BAD:
        try:
            d = assemble(src, A)
        except Exception:
            continue
        raise AssertionError(f'accepted {src} {d.hex()}')
    print(f'PASS {len(BAD)} faulting forms rejected')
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
    assert digest == ('20b82069fd611ab1d58b8db465ccb0307ec5'
                      'b13a4c01831f5fb65ec1d7607947'), digest
    print('PASS W293 hash unchanged pools 33B/8B')


if __name__ == '__main__':
    main()
