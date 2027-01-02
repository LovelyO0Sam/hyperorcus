"""CFG185 W276-W279 note dead-branch fix, configurator 1.85.

The schema 0x257-0x25a warning ternary preceded the
==0x25a/0x259/0x258/0x257 description branches, so
W276/W277/W278/W279 descriptions were unreachable
(only the warning showed). Warning is now an
independent prefix group; descriptions reachable,
warning and upgrade target preserved. Also binds
lead/release sampling math constants and mirrors
their boundaries. Driver exe not compiled locally.
"""
import re
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
page = (LAB / 'h20-driver' / 'SensorLockPage.cs').read_text(
    encoding='utf-8-sig')
# Structure: warning group, then == group, then rest.
i_warn = page.index('Schema>=0x257 && st.Cfg.Schema<=0x25a')
i_25a = page.index('Schema==0x25a', i_warn)
i_257 = page.index('Schema==0x257', i_warn)
i_256 = page.index('Schema==0x256', i_warn)
assert i_warn < i_25a < i_257 < i_256
assert 'INVSTATE fault，请升级 W293。" : "")+(' in page
assert '领先 +48 继承。曝光尚未实测。" : "")+(' in page
for desc in ('行为与 W278 相同', '取消自适应、只保留逐拍门控',
             '行为与 W276 相同', 'worker 排空合并'):
    assert desc in page, desc
s = re.sub(r'"(?:\\.|[^"\\])*"', '""', page)
assert s.count('(') == s.count(')')
assert s.count('{') == s.count('}')
# Upgrade targets unchanged from CFG184.
targets = {}
for name in ('AutoRecovery.cs', 'SensorLockPage.cs',
             'OrcusDriver.cs'):
    text = (LAB / 'h20-driver' / name).read_text(
        encoding='utf-8-sig')
    for m in re.finditer(r'(?:upgrade to|请升级|升级至|'
                         r'自适应请升级) ?W(\d+)', text):
        targets[int(m.group(1))] = targets.get(
            int(m.group(1)), 0) + 1
assert targets == {237: 1, 293: 21}, targets
assert '不要刷/不要用' in page
build = (LAB / 'h20-driver/build_driver.py').read_text()
assert "--v185" in build and '1.85.exe' in build
print('PASS CFG185 W276-W279 notes reachable, warning '
      'preserved, v185 build entry')
# Sampling math mirrors (constants bound from source).
assert 'double lead=(1629+16*(Math.Min(92,' in page
assert '(st.Cfg.Schema>=0x24b ? 576 : 304)' in page
assert '210-2*(int)rPeriod.Value' in page
assert '2*(int)rPeriod.Value-160' in page
for period in range(80, 106):
    lead = (1629 + 16 * (min(92, period) - 91)) / 16.0
    assert lead == (1629 / 16 + min(92, period) - 91)
    assert 90.8125 <= lead <= 102.8125
    for base in (576, 304):
        rel_a = (base + 210 - 2 * period) / 16.0
        rel_g = (base + 2 * period - 160) / 16.0
        assert rel_a * 16 == base + 210 - 2 * period
        assert rel_g * 16 == base + 2 * period - 160
print('PASS lead/release sampling math boundaries exact '
      '(period 80..105, clamp 92)')
