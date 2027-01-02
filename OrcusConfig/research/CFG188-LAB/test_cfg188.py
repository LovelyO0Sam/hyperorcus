"""CFG188 configurator 1.88 manual-arm refusal.

State-machine/warning census: AutoRecovery
refuses to re-arm W261 (hang, all modes) and
W273/W274/W276 (merge-branch jump, all modes),
but manual APPLY only warned and still armed
them. ApplyAll now refuses to arm schema
0x249 / 0x255-0x257 with lock checked; APPLY
with lock off still applies other parameters.
Also adds the missing Windows test ps1 for
1.87 (CFG187) and 1.88. Driver exe not
compiled locally (no csc). Firmware unchanged.
"""
import re
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
driver = (LAB / 'h20-driver' / 'OrcusDriver.cs').read_text(
    encoding='utf-8-sig')
assert 'CFG188: manual APPLY must not arm' in driver
assert 'st.Cfg.Schema == 0x249 || (st.Cfg.Schema >= 0x255' \
    ' && st.Cfg.Schema <= 0x257' in driver
assert driver.count('已拒绝接管，请升级 W293') == 2
assert '取消勾选允许接管后仍可应用其他参数' in driver
# Refusal sits before any write: ahead of loading=true.
assert driver.index('CFG188') < driver.index(
    'loading = true; btnApply.Enabled = false;')
print('PASS manual APPLY arm refusal W261/W273-W276')
for v in ('187', '188'):
    ps1 = (LAB / 'h20-driver' / f'test_r1_v{v}.ps1') \
        .read_bytes().decode('utf-8-sig')
    assert f'OrcusH20Config-1.{v}.exe' in ps1
    assert '1.86.exe' not in ps1
print('PASS test_r1_v187.ps1 + test_r1_v188.ps1 present')
build = (LAB / 'h20-driver/build_driver.py').read_text()
assert '--v188' in build and '1.88.exe' in build
assert '--v187' in build and '1.87.exe' in build
print('PASS v187/v188 build entries')
page = (LAB / 'h20-driver' / 'SensorLockPage.cs').read_text(
    encoding='utf-8-sig')
auto = (LAB / 'h20-driver' / 'AutoRecovery.cs').read_text(
    encoding='utf-8-sig')
for pat in ('Schema>=0x255 && st.Cfg.Schema<=0x257',
            'Schema>=0x25b && st.Cfg.Schema<=0x267',
            'Schema>=0x25d && st.Cfg.Schema<=0x262',
            'schema>=0x253 && schema<=0x265'):
    assert pat in page, pat
for pat in ('Schema >= 0x255 && Schema <= 0x257',
            'Schema >= 0x25b && Schema <= 0x267',
            'Schema >= 0x25d && Schema <= 0x262',
            'Schema >= 0x253 && Schema <= 0x265',
            'Schema == 0x249 && LockOn'):
    assert pat in auto, pat
print('PASS fault ranges census exact both files')
targets = {}
for name in ('AutoRecovery.cs', 'SensorLockPage.cs',
             'OrcusDriver.cs'):
    text = (LAB / 'h20-driver' / name).read_text(
        encoding='utf-8-sig')
    for m in re.finditer(r'(?:upgrade to|请升级|升级至|'
                         r'自适应请升级) ?W(\d+)', text):
        targets[int(m.group(1))] = targets.get(
            int(m.group(1)), 0) + 1
assert targets == {237: 1, 293: 26}, targets
for text in (page, auto, driver):
    s = re.sub(r'"(?:\\.|[^"\\])*"', '""', text)
    assert s.count('(') == s.count(')')
    assert s.count('{') == s.count('}')
print('PASS targets {237:1, 293:26}, brace balance')
