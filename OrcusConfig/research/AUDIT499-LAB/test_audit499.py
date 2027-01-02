"""AUDIT499 historical rebuild under AUDIT498 guard.

Reruns the AUDIT319 gate: 21 shipped generations
byte-identical with the branch-label/ldrsb-pld-vldr/
quad/value guard active (W274/W276 only via
the known-fault allowance; do not flash
W273/W274/W276).
"""
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'AUDIT319-LAB'))
import test_audit319


def main():
    test_audit319.main()
    print('PASS AUDIT499 historical rebuild under '
          'AUDIT498 guard')


if __name__ == '__main__':
    main()
