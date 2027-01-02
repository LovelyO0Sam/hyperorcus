"""CFG189 configurator 1.89 restore-axis arm refusal.

Full arm-path census (manual/auto/preset/restore):
- manual APPLY arm + legacy retry arm: CFG188
  refusal before any write (retry is non-R1 only,
  fault schemas are R1).
- AutoRecovery arm: Fault261/FaultMerge (and
  other fault classes) refused before any write.
- TryRestoreR1Preset arm: schema == 0x234 only.
- presets (FillR1Preset): fill UI only, APPLY
  writes, so CFG188 covers them.
- RestoreR1Axis re-arm (already armed): had NO
  fault refusal -- real gap. Now refuses schema
  0x249 / 0x255-0x257 when Mode==3, before the
  sensor reset; Mode==0 restore (no arm) still
  works. Also fixes test_r1_v187/v188.ps1 loading
  1.187/1.188.exe (build emits 1.87/1.88.exe) and
  adds test_r1_v189.ps1. Driver exe not compiled
  locally (no csc). Firmware unchanged.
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

# Every SensorArm call site is accounted for.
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

# Restore-axis refusal before sensor reset.
assert 'CFG189: restore-axis re-arms' in page
assert 'before.Mode==3 && (before.Schema==0x249 ||' in page
assert '(before.Schema>=0x255 && before.Schema<=0x257))' in page
assert page.count('已拒绝重新接管，请升级 W293') == 2
assert page.index('CFG189') < page.index('Diag(15,true,null)')
print('PASS restore-axis arm refusal W261/W273-W276')

# Other paths keep their guards.
assert 'CFG188: manual APPLY must not arm' in driver
assert 'cfg.Schema!=0x234' in driver
assert 'desired.Fault261' in auto
assert 'desired.FaultMerge' in auto
assert auto.index('desired.FaultMerge') < \
    auto.index('dev.SensorArm();')
fill = page[page.index('void FillR1Preset'):]
fill = fill[:fill.index('void ProbeR1')]
assert 'SensorArm' not in fill and 'WriteR1' not in fill
assert '点击 APPLY' in fill
print('PASS manual/auto/preset/preset-restore guards intact')

for v in ('187', '188', '189'):
    ps1 = (drv / f'test_r1_v{v}.ps1').read_bytes().decode(
        'utf-8-sig')
    assert f'OrcusH20Config-1.{v[1:]}.exe' in ps1, v
    assert f'1.{v}.exe' not in ps1, v
print('PASS test_r1_v187/v188 ps1 names fixed, v189 added')
build = (drv / 'build_driver.py').read_text()
assert '--v189' in build and '1.89.exe' in build
print('PASS v189 build entry')
for text in (page, auto, driver):
    s = re.sub(r'"(?:\\.|[^"\\])*"', '""', text)
    assert s.count('(') == s.count(')')
    assert s.count('{') == s.count('}')
print('PASS brace balance')
