"""AUDIT388 configurator/firmware consistency expansion.

Static machine checks beyond AUDIT361:
- PackR1 bounds match cfg_set8 acceptance model
  (phase<=124, period 80..105, gain<=4, run 8..248
  step 8, run40 encoded as 0)
- PackR1Ex legacy mask matches cfg_set8 (0x03 from
  schema 0x25d idle bit, else 0x13; 12/192 pairs and
  highDpi<=4 rejected)
- ParseR1 gate/adaptive bits match config-word layout
  (phase bit7 gate, period bit7 adaptive, adaptive
  requires gate), mode set {0,2,3}
- IsR1 upper bound == current schema 0x268
- ProbePage restricted to GET pages 4/8; APPLY uses
  page8 SET with 5-byte data; stop/reinit page 15
- build_driver latest version v183, OrcusDriver
  software-version strings uniform
Driver exe not compiled locally (no csc).
"""
import re
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
page = (LAB / 'h20-driver/SensorLockPage.cs').read_text(
    encoding='utf-8-sig')
driver = (LAB / 'h20-driver/OrcusDriver.cs').read_text(
    encoding='utf-8-sig')
build = (LAB / 'h20-driver/build_driver.py').read_text()


def need(needle, text=page):
    assert needle in text, needle


# PackR1 bounds.
need('phase<0 || phase>124 || period<80 || period>105 '
     '|| gain<0 || gain>4')
need('run<8 || run>248 || run%8!=0')
need('gain | (run==40 ? 0 : run)')
print('PASS PackR1 bounds match cfg_set8 model')

# PackR1Ex legacy mask.
need('legacyFlags&(schema>=0x25d?0x03:0x13)')
need('(legacyFlags&12)==12 || (legacyFlags&192)==192')
need('highDpi<0 || highDpi>4')
print('PASS PackR1Ex legacy mask match')

# ParseR1 bits/modes.
need('c.Gate=(c.Phase&128)!=0')
need('(c.Period&128)!=0')
need('if (!c.Gate) throw')
need('c.Mode!=0 && c.Mode!=2 && c.Mode!=3')
need('schema>=0x230 && schema<=0x268')
print('PASS ParseR1 gate/adaptive/mode/schema bounds')

# Probe/APPLY surfaces.
probe = page[page.index('ProbePage'):page.index('ProbePage') + 400]
assert 'page!=4 && page!=8' in probe, probe
need('Diag(8,true,data)')
need('data.Length!=(c.Schema>=0x234 ? 5 : 3)')
need('Diag(15,true,null)')
print('PASS probe GET 4/8 only, APPLY page8 5-byte, stop p15')

# Versions.
versions = re.findall(r"versions\['--v(\d+)'\]", build)
assert versions == sorted(versions, key=int)
assert versions[-1] == '183', versions
sw = set(re.findall(r'Software Version : (V[0-9.]+)', driver))
assert len(sw) == 1, sw
print(f'PASS build latest v183, software version uniform {sw}')
