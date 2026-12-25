"""Find all FWFILE-type-string pushes and nearby resource IDs in EGG PE code (read-only)."""
import sys, struct, re
sys.path.insert(0, r'D:\code\ViperV4Pro-OpenConfig\OrcusConfig\bin\env\Lib\site-packages')
import pefile
from capstone import Cs, CS_ARCH_X86, CS_MODE_32

f=sys.argv[1]
pe=pefile.PE(f,fast_load=False); IB=pe.OPTIONAL_HEADER.ImageBase
sec=next(s for s in pe.sections if s.Name.rstrip(b'\0')==b'.text')
tva=IB+sec.VirtualAddress; code=sec.get_data()[:sec.Misc_VirtualSize]
md=Cs(CS_ARCH_X86,CS_MODE_32); md.detail=True

# find wide string "FWFILE" in file, map to VA
raw=open(f,'rb').read()
def off2va(o):
    for s in pe.sections:
        if s.PointerToRawData<=o<s.PointerToRawData+s.SizeOfRawData:
            return IB+s.VirtualAddress+(o-s.PointerToRawData)
for m in re.finditer('FWFILE'.encode('utf-16-le'), raw):
    va=off2va(m.start())
    if va is None:
        continue
    pat=b'\x68'+struct.pack('<I',va)
    sites=[m2.start() for m2 in re.finditer(re.escape(pat), code)]
    print('\nwide FWFILE @file 0x%x VA 0x%x : %d push sites %s'%(m.start(),va,len(sites),[hex(tva+x) for x in sites]))
    for o in sites:
        a=tva+o
        print('\n--- context around 0x%x ---'%a)
        for i in md.disasm(code[o:o+180], a):
            print('  0x%08x  %s'%(i.address,i.mnemonic+' '+i.op_str))
            if i.mnemonic=='ret': break
