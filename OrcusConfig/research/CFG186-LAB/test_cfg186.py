"""CFG186 configurator 1.86: R1Name future schema +
adaptive-branch do-not-flash warning.

R1Name fallback formula W+(235+Schema-0x230)
collides for future schemas (0x269 -> W292,
should be W294); future schemas now name from
the W293 anchor, known/old names unchanged,
IsR1 upper bound unchanged (future schema is
named, not treated as known R1). Warning
reachability census over UpdateGateNote
branches: adaptive branch lacked the
W273/W274/W276 merge-branch do-not-flash
warning (only generic adaptive upgrade warn);
now prefixed there too. Gate/continuous already
carried it via warn. Driver exe not compiled
locally (no csc).
"""
import re
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
page = (LAB / 'h20-driver' / 'SensorLockPage.cs').read_text(
    encoding='utf-8-sig')
assert 'Schema>0x268 ? "W"+(293+Schema-0x268)' in page
assert '"W"+(235+Schema-0x230)' in page
assert 'schema>=0x230 && schema<=0x268' in page


def r1name(schema):
    known = {int(a, 16): w for a, w in re.findall(
        r'Schema==(0x[0-9a-fA-F]+) \? "(W\d+)"', page)}
    if schema in known:
        return known[schema]
    if schema > 0x268:
        return 'W' + str(293 + schema - 0x268)
    return 'W' + str(235 + schema - 0x230)


assert r1name(0x230) == 'W235'
assert r1name(0x23d) == 'W248'
assert r1name(0x269) == 'W294'
assert r1name(0x26a) == 'W295'
assert r1name(0x268) == 'W293'
names = [r1name(s) for s in range(0x230, 0x270)]
assert len(names) == len(set(names)), names
print('PASS R1Name future schema naming, no collisions '
      '0x230..0x26f')

# Warning census: merge do-not-flash warn appears in
# warn prefix and adaptive branch; upgrade targets.
assert page.count('W273/W274/W276 深度≥2 合并分支误编码跳野') == 2
assert page.count('不要刷/不要用') == 3
targets = {}
for name in ('AutoRecovery.cs', 'SensorLockPage.cs',
             'OrcusDriver.cs'):
    text = (LAB / 'h20-driver' / name).read_text(
        encoding='utf-8-sig')
    for m in re.finditer(r'(?:upgrade to|请升级|升级至|'
                         r'自适应请升级) ?W(\d+)', text):
        targets[int(m.group(1))] = targets.get(
            int(m.group(1)), 0) + 1
assert targets == {237: 1, 293: 22}, targets
s = re.sub(r'"(?:\\.|[^"\\])*"', '""', page)
assert s.count('(') == s.count(')')
assert s.count('{') == s.count('}')
build = (LAB / 'h20-driver/build_driver.py').read_text()
assert '--v186' in build and '1.86.exe' in build
ps = (LAB / 'h20-driver/test_r1_v186.ps1').read_bytes()
assert b'1.86.exe' in ps
print('PASS adaptive do-not-flash warning reachable, '
      'targets {237:1, 293:22}, v186 build entry')
