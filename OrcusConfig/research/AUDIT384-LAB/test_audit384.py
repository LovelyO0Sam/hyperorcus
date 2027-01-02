"""AUDIT384 historical rebuild under AUDIT383 guards.

Reruns the AUDIT319 historical rebuild gate (21
delivered generations W253/W269/W274/W276-W293
byte-identical; W274/W276 via the known-fault
opt-out only) with the AUDIT383 immediate/bitfield
guards active. No firmware change.
"""
import importlib.util
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    'audit319', LAB.parent / 'AUDIT319-LAB' / 'test_audit319.py')
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

if __name__ == '__main__':
    mod.main()
    print('PASS AUDIT384 historical rebuild under new guards')
