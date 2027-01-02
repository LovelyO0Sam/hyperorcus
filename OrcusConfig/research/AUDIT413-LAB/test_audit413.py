"""AUDIT413 regression sweep wrapper.

Runs AUDIT363/366/371/375/377/381 exact tests in
subprocesses; all must PASS (guards added since
383/408 must not perturb firmware models).
"""
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
ROOT = LAB.parents[2]


def main():
    for n in (363, 366, 371, 375, 377, 381):
        test = LAB.parent / f'AUDIT{n}-LAB' / f'test_audit{n}.py'
        r = subprocess.run([sys.executable, str(test)],
                           capture_output=True, text=True,
                           cwd=ROOT, timeout=900)
        assert r.returncode == 0, (n, r.stdout, r.stderr)
        assert 'PASS' in r.stdout, (n, r.stdout)
        print(f'PASS AUDIT{n} regression')
    print('PASS AUDIT413 regression sweep 6/6')


if __name__ == '__main__':
    main()
