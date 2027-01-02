"""Offline ORCUS H20 1.10 mouse build for W271."""
from pathlib import Path
import sys, hashlib
LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87

def build():
    return firmware87.build(extended=271)

if __name__ == "__main__":
    b, im = build()
    path = LAB / "W271.hex"
    b.write(path)
    print(hashlib.sha256(path.read_bytes()).hexdigest(), sum(z-a for a,z in b.pools))
