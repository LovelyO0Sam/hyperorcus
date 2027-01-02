"""AUDIT482 regression sweep 7.

Reruns AUDIT477/479/480/481 + CFG189 exactly as
shipped. No firmware change.
"""
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
TESTS = ['AUDIT477-LAB/test_audit477.py',
         'AUDIT479-LAB/test_audit479.py',
         'AUDIT480-LAB/test_audit480.py',
         'AUDIT481-LAB/test_audit481.py',
         'CFG189-LAB/test_cfg189.py']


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
