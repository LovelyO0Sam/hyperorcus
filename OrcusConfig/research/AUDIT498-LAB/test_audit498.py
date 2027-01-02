"""AUDIT498 nul/end/section/org/s-dup guard.

Assembler probe round 17: a NUL byte truncates
the source silently (following code dropped);
.end drops following code; .data section
switch makes .word label emit zero, .rodata
switches section, .org .+4 zero-fills a gap
(like the rejected .=.+N) and .app-file hangs
Keystone; s-register duplicate lists
(vpop/vstm/vldm/vpush/fldm/fstm {s0,s0})
deduplicate silently; vldm/vstm with pc base
is UNPREDICTABLE yet encodes. assemble()
rejects all 18 forms; 7 exact forms (.abort/
.warning metadata, .zero fill, vpush/vldm
ranges, escaped NUL in .ascii) still assemble
byte-identical. W293 hash unchanged.
Toolchain only.
"""
import os,sys,hashlib,tempfile
from pathlib import Path
LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))
sys.path.insert(0, str(LAB.parent.parent / 'bin' / 'source'))
os.environ['HYPERORCUS_STRICT_CBZ']='1'
from superlamzu.common import assemble
import firmware87
A=0xE086000


def main():
    BAD=[['mov r0,#5\x00','mov r1,#6'],
     ['mov r0,#5','.end','mov r1,#6'],
     ['.macro m','mov r0,#5','.end','mov r1,#6','.endm','m'],
     ['.data','far:','.word far'],['.rodata','far:','.word far'],
     ['.org .+4','mov r0,#5'],['.app-file "x"','mov r0,#5'],
     ['vpop {s0,s0}'],['vstmia r0!,{s0,s0}'],
     ['vldmia r0!,{s0,s0}'],['vpush {s0,s0}'],
     ['fldmias r0!,{s0,s0}'],['fstmias r0!,{s0,s0}'],
     ['vpop {s31,s31}'],['it eq','vpopeq {s0,s0}'],
     ['vldmia pc!,{s0}'],['vstmia pc!,{s0}'],
     ['vldmia r15!,{s0}']]
    OK={'mov r0,#5':bytes.fromhex('4ff00500'),
     '.abort\nmov r0,#5':bytes.fromhex('4ff00500'),
     '.warning "x"\nmov r0,#5':bytes.fromhex('4ff00500'),
     '.zero 2,0x12':bytes.fromhex('1212'),
     'vpush {s0-s3}':bytes.fromhex('2ded040a'),
     'vldmia r0!,{s0-s3}':bytes.fromhex('b0ec040a'),
     '.ascii "a\\0b"':bytes.fromhex('610062')}
    for src in BAD:
        try: d=assemble(src,A)
        except Exception: continue
        raise AssertionError(f'accepted {src} {len(d)}B {d[:8].hex()}')
    print(f'PASS {len(BAD)} round-17 forms rejected')
    for src,want in OK.items():
        got=assemble(src.split('\n'),A)
        assert got==want,(src,got.hex(),want.hex())
    print(f'PASS {len(OK)} exact forms still assemble')
    b,im=firmware87.build(extended=293)
    free=[(a,z-a) for a,z in b.pools if z>a]
    assert (sum(n for _,n in free),max(n for _,n in free))==(33,8)
    with tempfile.NamedTemporaryFile(suffix='.hex',delete=False) as f: path=Path(f.name)
    b.write(path); digest=hashlib.sha256(path.read_bytes()).hexdigest(); path.unlink()
    assert digest=='20b82069fd611ab1d58b8db465ccb0307ec5b13a4c01831f5fb65ec1d7607947',digest
    print('PASS W293 hash unchanged pools 33B/8B')


if __name__ == '__main__':
    main()
