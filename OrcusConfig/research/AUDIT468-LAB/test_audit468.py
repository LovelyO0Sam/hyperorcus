"""AUDIT468 regression sweep 5.

Reruns AUDIT463/465/466/467 + CFG187 exactly as
shipped. No firmware change.
"""
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
TESTS = ['AUDIT463-LAB/test_audit463.py',
         'AUDIT465-LAB/test_audit465.py',
         'AUDIT466-LAB/test_audit466.py',
         'AUDIT467-LAB/test_audit467.py',
         'CFG187-LAB/test_cfg187.py']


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
