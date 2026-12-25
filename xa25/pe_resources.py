"""Read-only PE resource / import / version / string survey for EGG tools."""
import sys, hashlib, re, struct
from pathlib import Path
import pefile

FILES = [
    r'D:\code\egg\Endgame Gear EL1 Firmware Updater 1.03.exe',
    r'D:\code\egg\Endgame Gear OP1 8k v2 Firmware Updater 1.13.exe',
    r'D:\code\egg\Endgame Gear EL1 Configuration Tool v1.01.exe',
    r'D:\code\egg\Endgame Gear OP1 8k v2 Configuration Tool v1.07.exe',
]

def walk(pe, entries, level=0, path=''):
    for e in entries:
        name = e.name.string.decode('utf-8', 'replace') if getattr(e, 'name', None) else None
        id_ = e.id
        label = name if name else str(id_)
        p = path + '/' + label
        if e.struct.DataIsDirectory:
            walk(pe, e.directory.entries, level + 1, p)
        else:
            data_rva = e.data.struct.OffsetToData
            size = e.data.struct.Size
            d = pe.get_data(data_rva, size)
            h = hashlib.sha256(d).hexdigest()
            # byte entropy
            import math, collections
            c = collections.Counter(d)
            ent = -sum((v/len(d))*math.log2(v/len(d)) for v in c.values()) if d else 0
            print('  RES %-40s rva=0x%08x size=%8d sha=%s ent=%.4f head=%s' %
                  (p, data_rva, size, h[:16], ent, d[:16].hex(' ')))

for f in FILES:
    path = Path(f)
    raw = path.read_bytes()
    print('\n' + '=' * 100)
    print('FILE', path.name, 'size', len(raw), 'sha256', hashlib.sha256(raw).hexdigest())
    pe = pefile.PE(str(path), fast_load=False)
    print('Machine 0x%04x  ImageBase 0x%08x  EntryPoint 0x%08x  EP section check' %
          (pe.FILE_HEADER.Machine, pe.OPTIONAL_HEADER.ImageBase, pe.OPTIONAL_HEADER.AddressOfEntryPoint))
    print('Characteristics 0x%04x  DLL? %s  Sections:' % (pe.FILE_HEADER.Characteristics, pe.is_dll()))
    for s in pe.sections:
        print('   %-10s VA=0x%08x VS=0x%08x RawPtr=0x%08x RawSize=0x%08x Char=0x%08x sha=%s' %
              (s.Name.rstrip(b'\0').decode(), pe.OPTIONAL_HEADER.ImageBase + s.VirtualAddress,
               s.Misc_VirtualSize, s.PointerToRawData, s.SizeOfRawData, s.Characteristics,
               hashlib.sha256(s.get_data()).hexdigest()[:16]))
    print('--- Imports ---')
    for desc in getattr(pe, 'DIRECTORY_ENTRY_IMPORT', []):
        dll = desc.dll.decode()
        names = [imp.name.decode() if imp.name else 'ord%d' % imp.ordinal for imp in desc.imports]
        print('  %-20s %s' % (dll, ', '.join(names)))
    print('--- Version ---')
    if hasattr(pe, 'VS_FIXEDFILEINFO'):
        print('  ', pe.VS_FIXEDFILEINFO)
    for fi in getattr(pe, 'FileInfo', []) or []:
        for t in fi:
            if hasattr(t, 'StringTable'):
                for st in t.StringTable:
                    print('  ', dict(st.entries))
    print('--- Resources ---')
    if hasattr(pe, 'DIRECTORY_ENTRY_RESOURCE'):
        walk(pe, pe.DIRECTORY_ENTRY_RESOURCE.entries)
    print('--- Interesting ASCII strings (>=6) ---')
    pat = re.compile(rb'[ -~]{6,}')
    kw = re.compile(rb'(?i)(fwfile|firmware|decrypt|encrypt|aes|crypt|sha|sign|verify|key|iv|seed|xor|lz|inflate|deflate|compress|unpack|bootloader|dfu|hid|feature|report|block|\.bin|\.fw|\.hex|http|usage|version|magic|manifest|nonce|chacha|rsa|ecc|crc)')
    seen = set()
    for m in pat.finditer(raw):
        s = m.group()
        if kw.search(s) and s not in seen:
            seen.add(s)
            print('  0x%06x %s' % (m.start(), s[:180].decode('ascii', 'replace')))
