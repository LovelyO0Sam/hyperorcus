"""Offline ORCUS H20 1.10 mouse build for W276."""
from pathlib import Path
import sys, hashlib
LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87

def build():
    return firmware87.build(extended=276)

if __name__ == "__main__":
    b, im = build()
    path = LAB / "W276.hex"
    b.write(path)
    print(hashlib.sha256(path.read_bytes()).hexdigest(), sum(z-a for a,z in b.pools))
    print('pools free:', [(hex(a), z-a) for a, z in b.pools if z > a])
    for name in ('getXY', 'putXY', 'dispatch', 'dequeue276', 'enqueue276',
                 'merge276', 'pend418', 'deadline276', 'edge276', 'delivery264'):
        print(name, hex(b.symbols[name]),
              [a['bytes'] for a in b.allocations if a['name'] == name])
