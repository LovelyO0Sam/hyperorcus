"""AUDIT427 regression sweep.

Reruns AUDIT416/418/420/423/425 in-process after
the AUDIT420/425 toolchain guards: sequence walk,
DMA invariants, both assembler guards, saturation
combination. No firmware change.
"""
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
TESTS = [416, 418, 420, 423, 425]


def main():
    for n in TESTS:
        path = LAB.parent / f'AUDIT{n}-LAB' / \
            f'test_audit{n}.py'
        r = subprocess.run(
            [sys.executable, str(path)],
            capture_output=True, text=True, timeout=600)
        assert r.returncode == 0, (n, r.stdout, r.stderr)
        print(f'PASS AUDIT{n} rerun')
    print(f'PASS regression sweep {len(TESTS)}/'
          f'{len(TESTS)}')


if __name__ == '__main__':
    main()
