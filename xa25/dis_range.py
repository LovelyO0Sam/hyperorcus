"""Disassemble a VA range of an EGG PE (read-only static disassembly)."""
import sys, struct
sys.path.insert(0, r'D:\code\ViperV4Pro-OpenConfig\OrcusConfig\bin\env\Lib\site-packages')
import pefile
from capstone import Cs, CS_ARCH_X86, CS_MODE_32

f = sys.argv[1]
start = int(sys.argv[2], 16); end = int(sys.argv[3], 16)
pe = pefile.PE(f, fast_load=False)
IB = pe.OPTIONAL_HEADER.ImageBase
iat = {}
for d in pe.DIRECTORY_ENTRY_IMPORT:
    for i in d.imports:
        iat[i.address] = (d.dll.decode()+'!'+ (i.name.decode() if i.name else 'ord%d'%i.ordinal)).replace('KERNEL32.dll!','K32!').replace('HID.DLL!','HID!')
sec = next(s for s in pe.sections if IB+s.VirtualAddress <= start < IB+s.VirtualAddress+s.Misc_VirtualSize)
va = IB+sec.VirtualAddress
code = sec.get_data()[start-va:end-va]
md = Cs(CS_ARCH_X86, CS_MODE_32); md.detail=True
for i in md.disasm(code, start):
    extra=''
    for o in i.operands:
        if o.type==3 and o.mem.base==0 and o.mem.index==0 and (o.mem.disp & 0xffffffff) in iat:
            extra='   ; '+iat[o.mem.disp & 0xffffffff]
    if i.mnemonic=='call' and i.op_str.startswith('0x'):
        t=int(i.op_str,16)
        if t in globals().get('syms',{}): extra='   ; '+syms[t]
    print('0x%08x  %-24s %-42s%s' % (i.address, i.bytes.hex(), i.mnemonic+' '+i.op_str, extra))
