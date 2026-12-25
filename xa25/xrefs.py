"""Direct-call xref & constant/pattern search over EGG updater .text (read-only)."""
import sys, struct, re, collections
sys.path.insert(0, r'D:\code\ViperV4Pro-OpenConfig\OrcusConfig\bin\env\Lib\site-packages')
import pefile
from capstone import Cs, CS_ARCH_X86, CS_MODE_32, CS_OP_IMM, CS_OP_MEM

f=sys.argv[1]
pe=pefile.PE(f,fast_load=False); IB=pe.OPTIONAL_HEADER.ImageBase
s=next(x for x in pe.sections if x.Name.rstrip(b'\0')==b'.text')
tva=IB+s.VirtualAddress; code=s.get_data()[:s.Misc_VirtualSize]
md=Cs(CS_ARCH_X86,CS_MODE_32); md.detail=True
ins=list(md.disasm(code,tva))
calls=collections.defaultdict(list)
consts=collections.defaultdict(list)
for i in ins:
    if i.mnemonic in ('call','jmp'):
        for o in i.operands:
            if o.type==CS_OP_IMM: calls[o.imm].append((i.address,i.mnemonic))
    for o in i.operands:
        if o.type==CS_OP_IMM: consts[o.imm&0xffffffff].append(i.address)
        elif o.type==CS_OP_MEM: consts[o.mem.disp&0xffffffff].append(i.address)

print('=== direct xrefs to selected functions ===')
for t in [int(x,16) for x in sys.argv[2:]]:
    print('  0x%08x : %s'%(t,[(hex(a),m) for a,m in calls.get(t,[])[:40]]))
print('\n=== immediates of interest ===')
for c in (0x25a60,0x25a7c,0x25c,0x260,0x400,0x10400,0x41,0x8f,0x5a3ca0):
    print('  0x%-8x : %d sites %s'%(c,len(consts.get(c,[])),[hex(x) for x in consts.get(c,[])[:20]]))
