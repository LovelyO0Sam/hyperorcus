"""CFG190 configurator 1.90 central SensorArm refusal.

Full write-surface census: every Diag(...,true)
and SensorArm call site accounted for. Manual
APPLY (CFG188), AutoRecovery (CFG187),
TryRestoreR1Preset (schema 0x234 only),
RestoreR1Axis re-arm (CFG189) and the legacy
retry arm (non-R1 only) each refuse or cannot
reach the all-mode hang/jump fault schemas
W261/W273-W276 -- but SensorArm itself had no
schema check, so a future call site forgetting
the refusal would hang/jump the mouse. Real
gap (defense in depth): SensorArm now refuses
lastSchema 0x249 / 0x255-0x257 before any
Diag(10) write; SensorStop (disarm) stays
available. Adds test_r1_v190.ps1 and build
--v190. Driver exe not compiled locally
(no csc). Firmware unchanged.
"""
import re
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
drv = LAB / 'h20-driver'
page = (drv / 'SensorLockPage.cs').read_text(
    encoding='utf-8-sig')
driver = (drv / 'OrcusDriver.cs').read_text(
    encoding='utf-8-sig')
auto = (drv / 'AutoRecovery.cs').read_text(
    encoding='utf-8-sig')

# Central guard inside SensorArm, before Diag(10).
arm = driver[driver.index('public void SensorArm()'):]
arm = arm[:2000]
assert 'CFG190: central arm refusal' in arm
assert 'lastSchema == 0x249' in arm
assert '(lastSchema >= 0x255 && lastSchema <= 0x257)' in arm
assert arm.index('CFG190') < arm.index('Diag(10, true')
assert '已拒绝接管，请升级 W293' in arm
print('PASS central SensorArm refusal W261/W273-W276')

# SensorStop (disarm) has no fault refusal.
stop = driver[driver.index('public void SensorStop()'):]
stop = stop[:stop.index('public void SensorArm()')]
assert 'Diag(9, true' in stop and '0x249' not in stop
print('PASS SensorStop disarm stays available')

# Arm call-site census unchanged: 5 sites.
sites = []
for name, text in (('SensorLockPage.cs', page),
                   ('OrcusDriver.cs', driver),
                   ('AutoRecovery.cs', auto)):
    for m in re.finditer(r'(?:dev\.)?SensorArm\(\);', text):
        sites.append(name)
assert sites == ['SensorLockPage.cs', 'OrcusDriver.cs',
                 'OrcusDriver.cs', 'OrcusDriver.cs',
                 'AutoRecovery.cs'], sites
print('PASS arm call-site census 5 sites accounted')

# Per-site guards intact.
assert 'CFG188: manual APPLY must not arm' in driver
assert 'CFG189: restore-axis re-arms' in page
assert 'cfg.Schema!=0x234' in driver
assert 'desired.Fault261' in auto
assert 'desired.FaultMerge' in auto
print('PASS manual/auto/preset/restore guards intact')

ps1 = (drv / 'test_r1_v190.ps1').read_bytes().decode(
    'utf-8-sig')
assert 'OrcusH20Config-1.90.exe' in ps1
assert '1.190.exe' not in ps1
build = (drv / 'build_driver.py').read_text()
assert '--v190' in build and '1.90.exe' in build
print('PASS test_r1_v190.ps1 + v190 build entry')
for text in (page, auto, driver):
    s = re.sub(r'"(?:\\.|[^"\\])*"', '""', text)
    assert s.count('(') == s.count(')')
    assert s.count('{') == s.count('}')
print('PASS brace balance')
