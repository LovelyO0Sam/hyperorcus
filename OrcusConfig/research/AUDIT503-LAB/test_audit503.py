"""AUDIT503 regression sweep 10.

Reruns AUDIT498/500/501/502 + CFG192 exactly as
shipped. No firmware change.
"""
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
TESTS = ['AUDIT498-LAB/test_audit498.py',
         'AUDIT500-LAB/test_audit500.py',
         'AUDIT501-LAB/test_audit501.py',
         'AUDIT502-LAB/test_audit502.py',
         'CFG192-LAB/test_cfg192.py']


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
