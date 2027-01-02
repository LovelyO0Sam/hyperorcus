"""AUDIT361 configurator schema/text consistency.

Machine-checks the driver sources against the known
fault table: every fault schema range appears in both
the all-mode warning text and AutoRecovery refusal, the
R1Name mapping is continuous with the single W275 skip,
and build_driver offers the current configurator.
"""
import re
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
page = (LAB / 'h20-driver/SensorLockPage.cs').read_text(
    encoding='utf-8-sig')
auto = (LAB / 'h20-driver/AutoRecovery.cs').read_text(
    encoding='utf-8-sig')
build = (LAB / 'h20-driver/build_driver.py').read_text()

# Fault table: (lo, hi, warning needle, refusal property)
FAULTS = [
    (0x253, 0x265, 'W271–W290', 'FaultGuardCbz'),
    (0x255, 0x257, 'W273/W274/W276', 'FaultMerge'),
    (0x257, 0x25A, 'W276–W279', 'FaultAdaptive'),
    (0x25B, 0x267, 'W280–W292', 'FaultOccupied'),
    (0x25D, 0x262, 'W282–W287', 'FaultDispatcher'),
    (0x260, 0x260, 'W285', 'FaultIdle'),
]
for lo, hi, needle, prop in FAULTS:
    assert needle in page or needle in auto, needle
    assert f'public bool {prop}' in auto, prop
    assert f'desired.{prop}' in auto, prop
    if lo != hi:
        assert f'0x{lo:x}' in auto.lower() or \
            f'0x{lo:03x}' in auto.lower(), (prop, lo)
        assert f'0x{hi:x}' in auto.lower() or \
            f'0x{hi:03x}' in auto.lower(), (prop, hi)
print(f'PASS {len(FAULTS)} fault ranges warned + refused')

# R1Name mapping: schema -> W number, W275 skipped.
pairs = re.findall(r'Schema==0x([0-9a-f]+) \? "W(\d+)"', page)
mapping = {int(s, 16): int(w) for s, w in pairs}
assert mapping[0x268] == 293 and mapping[0x240] == 252
for schema in range(0x240, 0x269):
    assert schema in mapping, hex(schema)
    want = schema - 0x240 + 252 + (1 if schema >= 0x257 else 0)
    assert mapping[schema] == want, (hex(schema),
                                     mapping[schema], want)
assert 275 not in mapping.values()
print('PASS R1Name mapping 0x240-0x268 continuous, W275 skip')

assert "--v183" in build and 'OrcusH20Config-1.83.exe' in build
assert 'W235 – W293' in page
print('PASS configurator 1.83 / W293 header consistent')
