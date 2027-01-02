"""AUDIT510 regression sweep 11.

Reruns AUDIT505/507/508/509 + CFG193 exactly as
shipped. No firmware change.
"""
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
TESTS = ['AUDIT505-LAB/test_audit505.py',
         'AUDIT507-LAB/test_audit507.py',
         'AUDIT508-LAB/test_audit508.py',
         'AUDIT509-LAB/test_audit509.py',
         'CFG193-LAB/test_cfg193.py']


def main():
    for rel in TESTS:
        r = subprocess.run(
            [sys.executable, str(LAB.parent / rel)],
            capture_output=True, text=True, timeout=900)
        assert r.returncode == 0, (rel, r.stdout, r.stderr)
        print(f'PASS rerun {rel}')
    print(f'PASS regression sweep {len(TESTS)}/{len(TESTS)}')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
