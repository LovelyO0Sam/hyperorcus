"""AUDIT439 regression sweep.

Reruns AUDIT431/433/434/436/437 and CFG184 under the
current tree. AUDIT435 is excluded: its stale-target
list was superseded by the CFG184 fix it motivated.
No firmware change.
"""
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
ROOT = LAB.parents[2]
TESTS = ['AUDIT431-LAB/test_audit431.py',
         'AUDIT433-LAB/test_audit433.py',
         'AUDIT434-LAB/test_audit434.py',
         'AUDIT436-LAB/test_audit436.py',
         'AUDIT437-LAB/test_audit437.py',
         'CFG184-LAB/test_cfg184.py']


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
