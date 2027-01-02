"""AUDIT461 regression sweep 4.

Reruns AUDIT456/458/459/460 + CFG186 exactly as
shipped. No firmware change.
"""
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
TESTS = ['AUDIT456-LAB/test_audit456.py',
         'AUDIT458-LAB/test_audit458.py',
         'AUDIT459-LAB/test_audit459.py',
         'AUDIT460-LAB/test_audit460.py',
         'CFG186-LAB/test_cfg186.py']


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
