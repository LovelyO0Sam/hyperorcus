from pathlib import Path
import sys, hashlib
LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
import firmware87


def build():
    return firmware87.build(extended=240)


if __name__ == "__main__":
    b, im = build()
    path = LAB / "W240B.hex"
    b.write(path)
    print(hashlib.sha256(path.read_bytes()).hexdigest(), b.pools)
