"""CFG187 configurator 1.87: W261 all-mode warning +
auto-restore re-arm refusal.

Warning census over UpdateGateNote branches found
the W261 hang warning only in the adaptive branch
(schema 0x249 per-schema text); gate/continuous
branches showed no warning, yet the W261 guard
overwrites unsaved r7 on the first locked tick in
every mode. AutoRecovery also had no W261 refusal,
so auto-restore would re-arm and hang the mouse.
Now: warn prefix (gate/continuous) carries the
W261 do-not-flash warning, adaptive text kept,
DesiredConfig.Fault261 (0x249 && LockOn) refuses
re-arm restore; lock-off param restore allowed.
Other fault ranges re-censused exact. Driver exe
not compiled locally (no csc).
"""
import re
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
page = (LAB / 'h20-driver' / 'SensorLockPage.cs').read_text(
    encoding='utf-8-sig')
auto = (LAB / 'h20-driver' / 'AutoRecovery.cs').read_text(
    encoding='utf-8-sig')
assert page.count('W261 启用 SensorLock 即死机') == 1
assert 'st.Cfg.Schema==0x249 ? "警告：W261' in page
assert 'W261 帧标记模式启用接管可能导致死机' in page
print('PASS W261 warning in warn prefix + adaptive text')
assert 'Schema == 0x249 && LockOn' in auto
assert 'desired.Fault261' in auto
assert 'refusing to re-arm; upgrade to W293' in auto
print('PASS Fault261 auto-restore re-arm refusal')
# Fault range census exact.
for pat in ('Schema>=0x255 && st.Cfg.Schema<=0x257',
            'Schema>=0x25b && st.Cfg.Schema<=0x267',
            'Schema>=0x25d && st.Cfg.Schema<=0x262',
            'schema>=0x253 && schema<=0x265'):
    assert pat in page, pat
for pat in ('Schema >= 0x255 && Schema <= 0x257',
            'Schema >= 0x25b && Schema <= 0x267',
            'Schema >= 0x25d && Schema <= 0x262',
            'Schema >= 0x253 && Schema <= 0x265',
            'Schema >= 0x257 && Schema <= 0x25a',
            'Schema == 0x260'):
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
assert targets == {237: 1, 293: 24}, targets
for text in (page, auto):
    s = re.sub(r'"(?:\\.|[^"\\])*"', '""', text)
    assert s.count('(') == s.count(')')
    assert s.count('{') == s.count('}')
build = (LAB / 'h20-driver/build_driver.py').read_text()
assert '--v187' in build and '1.87.exe' in build
print('PASS targets {237:1, 293:24}, v187 build entry')
