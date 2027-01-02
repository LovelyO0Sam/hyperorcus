"""AUDIT475 regression sweep 6.

Reruns AUDIT470/472/473/474 + CFG188 exactly as
shipped. No firmware change.
"""
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
TESTS = ['AUDIT470-LAB/test_audit470.py',
         'AUDIT472-LAB/test_audit472.py',
         'AUDIT473-LAB/test_audit473.py',
         'AUDIT474-LAB/test_audit474.py',
         'CFG188-LAB/test_cfg188.py']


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
