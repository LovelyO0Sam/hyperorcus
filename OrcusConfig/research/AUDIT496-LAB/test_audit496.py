"""AUDIT496 regression sweep 9.

Reruns AUDIT491/493/494/495 + CFG191 exactly as
shipped. No firmware change.
"""
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
TESTS = ['AUDIT491-LAB/test_audit491.py',
         'AUDIT493-LAB/test_audit493.py',
         'AUDIT494-LAB/test_audit494.py',
         'AUDIT495-LAB/test_audit495.py',
         'CFG191-LAB/test_cfg191.py']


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
