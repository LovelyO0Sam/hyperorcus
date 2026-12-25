"""Extract all FWFILE resources to a local read-only research dir (no vendor redistribution)."""
import hashlib
from pathlib import Path
import pefile

OUT = Path(r'D:\code\xa25\egg_fw')
OUT.mkdir(exist_ok=True)
FILES = {
    'EL1': r'D:\code\egg\Endgame Gear EL1 Firmware Updater 1.03.exe',
    'OP1': r'D:\code\egg\Endgame Gear OP1 8k v2 Firmware Updater 1.13.exe',
}

def walk(pe, entries, path, tag):
    for e in entries:
        name = e.name.string.decode('utf-8', 'replace') if getattr(e, 'name', None) else None
        label = name if name else str(e.id)
        p = path + '/' + label
        if e.struct.DataIsDirectory:
            walk(pe, e.directory.entries, p, tag)
        else:
            if path.startswith('/FWFILE'):
                d = pe.get_data(e.data.struct.OffsetToData, e.data.struct.Size)
                rid = path.split('/')[2]
                f = OUT / ('%s_%s.bin' % (tag, rid))
                f.write_bytes(d)
                print(f.name, len(d), hashlib.sha256(d).hexdigest())

for tag, f in FILES.items():
    pe = pefile.PE(f, fast_load=False)
    walk(pe, pe.DIRECTORY_ENTRY_RESOURCE.entries, '', tag)
