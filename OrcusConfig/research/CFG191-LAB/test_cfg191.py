"""CFG191 configurator 1.91 strict desired-file parse.

DesiredConfig.Parse previously accepted a
truncated/corrupt desired-config.txt with
default-zero fields (missing phase/period/lock
parse as 0/false and pass Validate) and
duplicate keys were last-wins, so auto-restore
could write parameters nobody captured. Real
gap: Parse now requires every Serialize key
exactly once (16 keys), bool fields 0/1, a
known polling rate, and rejects malformed
non-empty lines. Fault-schema refusals and
central SensorArm refusal unchanged. Adds
test_r1_v191.ps1 and build --v191. Driver exe
not compiled locally (no csc). Firmware
unchanged.
"""
import re
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
drv = LAB / 'h20-driver'
auto = (drv / 'AutoRecovery.cs').read_text(
    encoding='utf-8-sig')
driver = (drv / 'OrcusDriver.cs').read_text(
    encoding='utf-8-sig')
page = (drv / 'SensorLockPage.cs').read_text(
    encoding='utf-8-sig')

# Serialize emits exactly the 16 keys Parse requires.
ser = auto[auto.index('public string Serialize()'):]
ser = ser[:ser.index('public static DesiredConfig Parse')]
keys = re.findall(r'Append\("(\w+)="\)', ser)
assert keys == ['version', 'schema', 'profile',
                'polling', 'receiver', 'lock', 'gate',
                'adaptive', 'phase', 'period', 'gain',
                'run', 'legacyFlags', 'legacyHighDpi',
                'flags', 'fps'], keys
print('PASS Serialize key census 16 keys')

parse = auto[auto.index('public static DesiredConfig Parse'):]
parse = parse[:parse.index('sealed partial class DriverForm')]
assert 'CFG191: strict desired-file parse' in parse
assert 'if (!seen.Add(k)) return null;' in parse
assert 'seen.Count != 16' in parse
assert 'if (eq <= 0) return null;' in parse
for field in ('receiver', 'lock', 'gate', 'adaptive'):
    assert f'k == "{field}"' in parse, field
for hz in (125, 250, 500, 1000, 2000, 4000, 8000):
    assert f'd.PollingHz != {hz}' in parse, hz
assert 'd.Validate()' in parse
print('PASS strict Parse: exact keys, bool 0/1, polling')

# Fault refusals unchanged.
assert 'desired.Fault261' in auto
assert 'desired.FaultMerge' in auto
assert 'CFG190: central arm refusal' in driver
assert 'CFG188: manual APPLY must not arm' in driver
assert 'CFG189: restore-axis re-arms' in page
print('PASS fault refusals intact')

ps1 = (drv / 'test_r1_v191.ps1').read_bytes().decode(
    'utf-8-sig')
assert 'OrcusH20Config-1.91.exe' in ps1
assert '1.191.exe' not in ps1
build = (drv / 'build_driver.py').read_text()
assert '--v191' in build and '1.91.exe' in build
print('PASS test_r1_v191.ps1 + v191 build entry')
for text in (page, auto, driver):
    s = re.sub(r'"(?:\\.|[^"\\])*"', '""', text)
    assert s.count('(') == s.count(')')
    assert s.count('{') == s.count('}')
print('PASS brace balance')
