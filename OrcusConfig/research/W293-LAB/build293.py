"""Offline ORCUS H20 1.10 mouse build for W293."""
from pathlib import Path
import os, sys, hashlib
LAB = Path(__file__).resolve().parent
os.environ.setdefault("HYPERORCUS_STRICT_CBZ", "1")
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87

def build():
    return firmware87.build(extended=293)

if __name__ == "__main__":
    b, im = build()
    path = LAB / "W293.hex"
    b.write(path)
    free = [(hex(a), z - a) for a, z in b.pools if z > a]
    print(hashlib.sha256(path.read_bytes()).hexdigest(),
          'pools total', sum(n for _, n in free),
          'max contiguous', max((n for _, n in free), default=0))
    print('pools free:', free)
    for name in ('idle282', 'enqueue289', 'merge284', 'edge281',
                 'deadline290', 'motion_hard', 'hw_arm_a',
                 'hw_arm_b', 'hw167_run', 'hw167_b2'):
        print(name, hex(b.symbols[name]),
              [a['bytes'] for a in b.allocations if a['name'] == name])
