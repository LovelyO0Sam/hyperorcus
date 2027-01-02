"""AUDIT484 branch-label/ldrsb-pld-vldr/quad/value guard.

Assembler probe round 15: plain branch to a
label/symbol beyond range wraps silently
(bl/b/beq/blx far via .rept+.space, bl/b
symbol far; only absolute # and label+offset
were verified, and cbz to the next instruction
encodes +4); ldrsb/ldrsh/pld/pli/vldr/ldrd
label far loads the wrong register/offset
(vldr far even decodes as ldc); strd/vstr
label stores to a wrapped PC offset;
.quad/.8byte numeric >= 2^64 hangs Keystone
and < -2^63 wraps; .value label emits zero;
rfeia/srsia/srsdb suffixes and legacy
f*-double forms (fldmiax {d0}, faddd, fmdrr)
bypass the A-profile/VFP-double guard;
cbz/cbnz . encodes +128; ldrd Rt==Rt2;
shift/division immediate expressions wrap
(#1<<-1/#1<<64 encode #0/#1,
(0xffffffff+1)/2 encodes 0x40000000, -5%3
encodes -2); branch label inside macro/if/
rept defeats target verification; and a
source emitting zero bytes (.if 0, .ifdef,
empty macro/rept) silently drops code.
assemble() rejects/verifies all 45 forms;
23 exact forms (incl. shipped strd r0,r0,
flds/fadds single, b/bl/beq ., in-range
.quad, #(1<<32)-1) still assemble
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
    BAD=[
     ['bl far','.rept 9000','.space 2000','.endr','far:','nop'],
     ['b far','.rept 9000','.space 2000','.endr','far:','nop'],
     ['beq far','.rept 600','.space 2000','.endr','far:','nop'],
     ['blx far','.rept 9000','.space 2000','.endr','far:','nop'],
     ['VAL=0x1e086100','bl VAL'],['VAL=0x1e086100','b VAL'],
     ['ldrsb r0,far']+['nop']*3000+['far:','nop'],
     ['ldrsh r0,far']+['nop']*3000+['far:','nop'],
     ['pld far']+['nop']*3000+['far:','nop'],
     ['pli far']+['nop']*3000+['far:','nop'],
     ['vldr s0,far']+['nop']*3000+['far:','nop'],
     ['ldrd r0,r1,far']+['nop']*3000+['far:','nop'],
     ['strd r0,r1,far','far:','nop'],['vstr s0,far','far:','nop'],
     ['.quad 18446744073709551616'],['.8byte 18446744073709551616'],
     ['.quad -9223372036854775809'],['.8byte -9223372036854775809'],
     ['.value far','far:','nop'],
     ['rfeia r0'],['srsia sp,#0x13'],['srsdb sp!,#0x13'],
     ['fldmiax r0!,{d0}'],['fstmiax r0!,{d0}'],['faddd d0,d1,d2'],
     ['fmdrr d0,r0,r1'],['fmrrd r0,r1,d0'],
     ['cbz r0,.'],['cbnz r0,.'],
     ['ldrd r0,r0,[r1]'],
     ['mov r0,#1<<-1'],['mov r0,#8>>-1'],['mov r0,#1<<64'],
     ['mov r0,#1<<100'],['.set S,-1','mov r0,#1<<S'],
     ['mov r0,#(0xffffffff+1)/2'],['mov r0,#-5%3'],
     ['mov r0,#1/0'],['mov r0,#1%0'],
     ['.if 0','mov r0,#5','.endif'],['.ifdef FOO','mov r0,#5','.endif'],
     ['.macro m','.endm','m'],['.rept 0','nop','.endr'],
     ['.macro m','bl far','.endm','m','far:','nop'],
     ['.rept 2','b far','.endr','far:','nop'],
    ]
    OK={
     'bl far\nfar:\nnop':bytes.fromhex('00f000f800bf'),
     'b far\nfar:\nnop':bytes.fromhex('ffe700bf'),
     'beq far\nfar:\nnop':bytes.fromhex('ffd000bf'),
     'ldrsb r0,far\nfar:\nnop':bytes.fromhex('9ff9000000bf'),
     'pld far\nfar:\nnop':bytes.fromhex('9ff800f000bf'),
     'vldr s0,far\nfar:\nnop':bytes.fromhex('9fed000a00bf'),
     'ldrd r0,r1,far\nfar:\nnop':bytes.fromhex('dfe9000100bf'),
     '.quad 18446744073709551615':bytes.fromhex('ffffffffffffffff'),
     '.quad -9223372036854775808':bytes.fromhex('0000000000000080'),
     '.value 0x1234':bytes.fromhex('3412'),
     'flds s0,[r0]':bytes.fromhex('90ed000a'),
     'fadds s0,s1,s2':bytes.fromhex('30ee810a'),
     'b .':bytes.fromhex('fee7'),
     'bl .':bytes.fromhex('fff7feff'),
     'beq .':bytes.fromhex('fed0'),
     'strd r0,r1,[r2]':bytes.fromhex('c2e90001'),
     'strd r0,r0,[r2,#8]':bytes.fromhex('c2e90200'),
     'mov r0,#1+2':bytes.fromhex('4ff00300'),
     'mov r0,#(1<<32)-1':bytes.fromhex('4ff0ff30'),
     'mov r0,#2*3+1':bytes.fromhex('4ff00700'),
     'mov r0,#1<<5':bytes.fromhex('4ff02000'),
     'VAL=0xe086100\nbl VAL':bytes.fromhex('00f07ef8'),
     'cbz r0,far\nnop\nfar:\nnop':bytes.fromhex('00b100bf00bf'),
    }
    # fix cbz ok expectation by printing if mismatch
    for src in BAD:
        try:
            d=assemble(src,A)
        except Exception as e:
            continue
        raise AssertionError(f'accepted {src} -> {len(d)}B {d[:8].hex()}')
    print(f'PASS {len(BAD)} round-15 forms rejected')
    for src,want in OK.items():
        got=assemble(src.split('\n'),A)
        assert got==want,(src,got.hex(),want.hex())
    print(f'PASS {len(OK)} exact forms still assemble')
    b,im=firmware87.build(extended=293)
    free=[(a,z-a) for a,z in b.pools if z>a]
    assert (sum(n for _,n in free),max(n for _,n in free))==(33,8)
    with tempfile.NamedTemporaryFile(suffix='.hex',delete=False) as f: path=Path(f.name)
    b.write(path); digest=hashlib.sha256(path.read_bytes()).hexdigest(); path.unlink()
    print('W293 hash',digest)
    assert digest=='20b82069fd611ab1d58b8db465ccb0307ec5b13a4c01831f5fb65ec1d7607947'
    print('PASS W293 hash unchanged pools 33B/8B')


if __name__ == '__main__':
    main()
