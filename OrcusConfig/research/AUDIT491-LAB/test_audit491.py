"""AUDIT491 coproc2/cps-mode/alias-range/symbol-adr guard.

Assembler probe round 16: coprocessor 2-suffix
forms (mrc2/mcr2/mcrr2/mrrc2/cdp2/ldc2/stc2)
bypass the A-profile guard; cps #mode and
cpsie i,#mode are A-profile mode changes;
sel/vmov with pc/sp operand are UNPREDICTABLE
yet encode; non-ASCII source crashes the
Keystone binding with UnicodeEncodeError;
alias register ranges (push {r0-sl,r5}) bypass
the duplicate-list guard and the stm/ldm
base-in-list checks, whose eager dict.get
default also crashed on {sp}/{lr}/{pc}/{ip}
lists; adr to a numeric symbol far wraps and
the bl-variant decode wraps identically,
masking it (intended now from the symbol
table); emitted output over 1MiB (.rept+.space
expansion) makes verification a build-time
DoS. assemble() rejects all 28 forms; 9 exact
forms (cpsie/cpsid, sel/vmov ordinary regs,
alias ranges without duplicates, stm {lr},
ASCII comment) still assemble byte-identical.
W293 hash unchanged. Toolchain only.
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
    BAD=[['mrc2 p15,0,r0,c1,c0,0'],['mcr2 p15,0,r0,c1,c0,0'],
     ['mcrr2 p15,0,r0,r1,c0'],['mrrc2 p15,0,r0,r1,c0'],
     ['cdp2 p15,0,c0,c1,c2,0'],['ldc2 p15,c0,far','far:','nop'],
     ['stc2 p15,c0,far','far:','nop'],
     ['cps #0x13'],['cpsie i,#0x13'],['cpsid f,#0x13'],
     ['sel pc,r0,r1'],['sel sp,r0,r1'],['sel r13,r0,r1'],
     ['vmov s0,pc'],['vmov pc,s0'],['vmov s0,sp'],
     ['.ascii "café"'],['café:','nop'],
     ['push {r0-sl,r5}'],['push {sl-r12,ip}'],
     ['stmia r0!,{r0-sl}'],['ldmia r0!,{r0-sl,r5}'],['ldmia r5!,{r0-sl}'],
     ['VAL=0x1e086100','adr r0,VAL'],
     ['.space 1048576','nop'],['.rept 600','.space 2000','.endr','nop'],
     ['bl far','.space 1048576','far:','nop'],['stmia r0!,{sp}']]
    OK={'cpsie i':bytes.fromhex('62b6'),'cpsid f':bytes.fromhex('71b6'),
     'sel r0,r1,r2':bytes.fromhex('a1fa82f0'),
     'vmov s0,r0':bytes.fromhex('00ee100a'),
     'push {r0-sl}':bytes.fromhex('2de9ff07'),
     'push {sl-r12}':bytes.fromhex('2de9001c'),
     'stmia r0!,{lr}':bytes.fromhex('a0e80040'),
     'mov r0,#5 // café':bytes.fromhex('4ff00500'),
     'VAL=0xe086100\nadr r0,VAL':bytes.fromhex('0ff2fc00')}
    for src in BAD:
        try: d=assemble(src,A)
        except Exception: continue
        raise AssertionError(f'accepted {src} {len(d)}B')
    print(f'PASS {len(BAD)} round-16 forms rejected')
    for src,want in OK.items():
        got=assemble(src.split('\n'),A)
        if want is not None: assert got==want,(src,got.hex(),want.hex())
        else: print(src,got.hex())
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
