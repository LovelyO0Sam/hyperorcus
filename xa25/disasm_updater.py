"""Static x86 disassembly + import/xref survey of EGG updaters. Read-only, never executes the PE."""
import sys, struct, hashlib, collections
from pathlib import Path
sys.path.insert(0, r'D:\code\ViperV4Pro-OpenConfig\OrcusConfig\bin\env\Lib\site-packages')
import pefile
from capstone import Cs, CS_ARCH_X86, CS_MODE_32, CS_OP_IMM, CS_OP_MEM

TARGET = sys.argv[1] if len(sys.argv)>1 else r'D:\code\egg\Endgame Gear EL1 Firmware Updater 1.03.exe'
pe = pefile.PE(TARGET, fast_load=False)
IB = pe.OPTIONAL_HEADER.ImageBase
text = next(s for s in pe.sections if s.Name.rstrip(b'\0')==b'.text')
tva = IB + text.VirtualAddress
code = text.get_data()[:text.Misc_VirtualSize]

# IAT: rva -> name
iat = {}
for desc in pe.DIRECTORY_ENTRY_IMPORT:
    for imp in desc.imports:
        nm = desc.dll.decode()+'!'+ (imp.name.decode() if imp.name else 'ord%d'%imp.ordinal)
        iat[IB + imp.address] = nm
        iat[imp.address] = nm

md = Cs(CS_ARCH_X86, CS_MODE_32); md.detail = True
ins = list(md.disasm(code, tva))
print('insns', len(ins), 'imagebase', hex(IB), 'text', hex(tva), 'size', hex(len(code)))

def resolve(va):
    return iat.get(va)

callxref = collections.defaultdict(list)   # import name -> [call sites]
immrefs = collections.defaultdict(list)    # immediate value -> [sites]
strrefs = collections.defaultdict(list)    # rdata va -> [sites]
for i in ins:
    for o in i.operands:
        if o.type == CS_OP_IMM:
            v = o.imm & 0xffffffff
            if resolve(v): callxref[resolve(v)].append(i.address)
            immrefs[v].append(i.address)
        elif o.type == CS_OP_MEM and o.mem.base == 0 and o.mem.index == 0:
            v = o.mem.disp & 0xffffffff
            if resolve(v): callxref[resolve(v)].append(i.address)
            strrefs[v].append(i.address)

KEY = ['KERNEL32.dll!FindResourceW','KERNEL32.dll!SizeofResource','KERNEL32.dll!LoadResource',
       'KERNEL32.dll!LockResource','HID.DLL!HidD_SetFeature','HID.DLL!HidD_GetFeature',
       'HID.DLL!HidP_GetCaps','HID.DLL!HidD_GetAttributes','HID.DLL!HidD_GetPreparsedData',
       'KERNEL32.dll!CreateFileW','KERNEL32.dll!WriteFile','KERNEL32.dll!ReadFile',
       'KERNEL32.dll!CreateThread','KERNEL32.dll!GetPrivateProfileStringW']
print('\n=== KEY IMPORT XREFS (call/jmp/ref sites) ===')
for k in KEY:
    xs = callxref.get(k,[])
    print('%-42s %d refs %s' % (k, len(xs), [hex(x) for x in xs[:30]]))

# locate "FWFILE" wide/ansi string in file and its VA
raw = Path(TARGET).read_bytes()
def rva_to_va(rva): return IB+rva
def off_to_va(off):
    for s in pe.sections:
        if s.PointerToRawData <= off < s.PointerToRawData+s.SizeOfRawData:
            return IB+s.VirtualAddress+(off-s.PointerToRawData)
    return None
for pat in (b'FWFILE', 'FWFILE'.encode('utf-16-le'), b'CONFIG', b'firmware', b'Firmware'):
    locs = [m.start() for m in __import__('re').finditer(__import__('re').escape(pat), raw)]
    print('\nSTRING', pat[:20], 'occurrences', [hex(x) for x in locs[:20]])
    for o in locs[:20]:
        va = off_to_va(o)
        print('   off=%s va=%s refs=%s' % (hex(o), hex(va) if va else None, [hex(x) for x in strrefs.get(va,[])[:20]], ))

# resource IDs as immediates
print('\n=== RESOURCE ID IMMEDIATE REFS ===')
for rid in (133,135,137,140,142,143,2052,0x804,66560,0x10400,65536,0x10000,1024,0x400,8,64,65):
    xs = immrefs.get(rid, [])
    print('  imm %-8d (0x%-6x) %3d sites %s' % (rid, rid, len(xs), [hex(x) for x in xs[:24]]))

# dump disassembly around each FindResourceW / LoadResource / SetFeature callsite
def fmt(i):
    return '0x%08x  %-28s %s' % (i.address, i.bytes.hex(), i.mnemonic+' '+i.op_str)
idx = {i.address:n for n,i in enumerate(ins)}
print('\n=== CONTEXT DISASSEMBLY ===')
seen=set()
for k in ('KERNEL32.dll!FindResourceW','KERNEL32.dll!SizeofResource','KERNEL32.dll!LoadResource',
          'KERNEL32.dll!LockResource','HID.DLL!HidD_SetFeature'):
    for a in callxref.get(k,[])[:12]:
        if a in seen: continue
        seen.add(a)
        n = idx.get(a)
        if n is None: continue
        print('\n--- %s @ %s ---' % (k, hex(a)))
        for j in ins[max(0,n-22):n+16]: print(' ', fmt(j))
