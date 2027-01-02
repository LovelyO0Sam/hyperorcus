"""CFG184 stale upgrade-target warnings fixed to W293.

AUDIT435 censused 18 upgrade phrases pointing at
W277/W280/W286/W288/W291 -- each itself fault-refused
(guard/occupied/dispatcher ranges). All now say W293;
do-not-flash wording and the W237 wireless-write
minimum are preserved. Configurator 1.84.
Driver exe not compiled locally (no csc).
"""
import re
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
texts = {}
for name in ('AutoRecovery.cs', 'SensorLockPage.cs',
             'OrcusDriver.cs'):
    texts[name] = (LAB / 'h20-driver' / name).read_text(
        encoding='utf-8-sig')
targets = {}
for text in texts.values():
    for m in re.finditer(r'(?:upgrade to|请升级|升级至|'
                         r'自适应请升级) ?W(\d+)', text):
        targets[int(m.group(1))] = targets.get(
            int(m.group(1)), 0) + 1
assert targets == {237: 1, 293: 21}, targets
assert '不要刷/不要用' in texts['SensorLockPage.cs']
assert 'W273/W274/W276' in texts['AutoRecovery.cs']
build = (LAB / 'h20-driver/build_driver.py').read_text()
assert "--v184" in build and '1.84.exe' in build
print('PASS CFG184 upgrade targets all W293 (21), '
      'do-not-flash preserved, v184 build entry')
