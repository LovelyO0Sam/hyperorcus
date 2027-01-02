"""Offline ORCUS H20 1.10 mouse build for W279."""
from pathlib import Path
import sys, hashlib
LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87

def build():
    return firmware87.build(extended=279)

if __name__ == "__main__":
    b, im = build()
    path = LAB / "W279.hex"
    b.write(path)
    free = [(hex(a), z - a) for a, z in b.pools if z > a]
    print(hashlib.sha256(path.read_bytes()).hexdigest(),
          'pools total', sum(n for _, n in free),
          'max contiguous', max(n for _, n in free))
    print('pools free:', free)
    print('slim279 savings vs unnarrowed ops:',
          sorted(((v, k) for k, v in b.slim279_savings.items() if v),
                 reverse=True))
    for name in ('getXY', 'putXY', 'dispatch', 'dequeue276', 'enqueue276',
                 'merge276', 'pend418', 'deadline278', 'edge278', 'edge276',
                 'delivery264', 'motion_completion', 'motion_hard',
                 'motion_watch', 'hw_arm_a', 'hw_start', 'hw_stop_c',
                 'hw167_b2', 'hw167_body', 'hw167_run'):
        print(name, hex(b.symbols[name]),
              [a['bytes'] for a in b.allocations if a['name'] == name])
