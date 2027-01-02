"""AUDIT452 regression sweep 3.

Reruns AUDIT447/449/450/451 + CFG185 exactly as
shipped. No firmware change.
"""
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
TESTS = ['AUDIT447-LAB/test_audit447.py',
         'AUDIT449-LAB/test_audit449.py',
         'AUDIT450-LAB/test_audit450.py',
         'AUDIT451-LAB/test_audit451.py',
         'CFG185-LAB/test_cfg185.py']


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
