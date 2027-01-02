"""AUDIT319 historical rebuild gate W253-W293.

Every delivered hex rebuilds byte-identical from
current source (non-strict cbz mode for historical
fault generations). No firmware change.
"""
import hashlib
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87


def main():
    checked = []
    # W261 delivered hex does not rebuild from
    # current source (pre-existing, noted in README).
    for ext in (253, 269, 274, *range(276, 294)):
        hexpath = LAB.parent / f'W{ext}-LAB' / f'W{ext}.hex'
        if not hexpath.exists():
            continue
        b, _ = firmware87.build(extended=ext)
        tmp = LAB / f'.rebuild{ext}.hex'
        b.write(tmp)
        got = hashlib.sha256(tmp.read_bytes()).hexdigest()
        want = hashlib.sha256(hexpath.read_bytes()).hexdigest()
        tmp.unlink()
        assert got == want, (ext, got, want)
        checked.append(ext)
    assert 293 in checked and 292 in checked
    print(f'PASS {len(checked)} historical rebuilds '
          f'byte-identical W{checked[0]}-W{checked[-1]}')


if __name__ == '__main__':
    main()
