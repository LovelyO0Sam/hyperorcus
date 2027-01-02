"""AUDIT445 regression sweep.

Reruns AUDIT441/443/444 under the
current tree. AUDIT435 excluded: stale-target
list superseded by CFG184.
No firmware change.
"""
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
ROOT = LAB.parents[2]
TESTS = ['AUDIT441-LAB/test_audit441.py',
         'AUDIT443-LAB/test_audit443.py',
         'AUDIT444-LAB/test_audit444.py']


def main():
    for t in TESTS:
        r = subprocess.run(
            [sys.executable, str(LAB.parent / t)],
            capture_output=True, text=True, timeout=900)
        assert r.returncode == 0, (t, r.stdout, r.stderr)
        print('PASS', t)
    print(f'PASS regression sweep {len(TESTS)}/{len(TESTS)}')


if __name__ == '__main__':
    main()
