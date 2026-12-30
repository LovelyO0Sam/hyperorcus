from pathlib import Path
import sys, hashlib
LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
import firmware87


def build():
    return firmware87.build(extended=233, sync_after=True)


if __name__ == "__main__":
    b, im = build()
    path = LAB / "W233S.hex"
    b.write(path)
    print(hashlib.sha256(path.read_bytes()).hexdigest(), "free", sum(e-a for a,e in b.pools))
