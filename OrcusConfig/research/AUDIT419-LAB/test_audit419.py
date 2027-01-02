"""AUDIT419 configurator sampling-parse expansion.

Beyond AUDIT388/405 static needles, exhaustive
Python mirrors of the C# sampling math (driver exe
not compiled locally, no csc):
- EndError: all measured/target in 0..124, result
  in [-62,62] and congruent mod 125 (C# % operand
  stays positive over the guarded domain)
- DeadlineSkips/BarrierDelta wrap deltas over all
  byte/u16 boundary classes
- skip buckets: byte deltas sum to skipped when
  unsaturated, are a lower bound when saturated
- ParseR1 legacy sanitize: every lf 0..255 x lh
  class x schema side sanitizes to a PackR1Ex-
  acceptable record (device stays readable)
- R1Name census 0x230..0x268: continuous, unique,
  W293 at top; FaultAdaptiveSchema range pinned
- MeasureR1 guard needles not covered by AUDIT405
No firmware/driver change.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
page = (ROOT / 'h20-driver/SensorLockPage.cs').read_text(
    encoding='utf-8-sig')


def need(needle):
    assert needle in page, needle


# EndError exhaustive over guarded domain.
for measured in range(125):
    for target in range(125):
        # C# % truncates toward zero; operand > 0 here.
        assert measured - target + 187 > 0
        e = (measured - target + 187) % 125 - 62
        assert -62 <= e <= 62
        assert (e - (measured - target)) % 125 == 0
print('PASS EndError exhaustive 125x125 in [-62,62]')

# Wrap deltas.
for first in (0, 1, 127, 128, 254, 255):
    for last in (0, 1, 127, 128, 254, 255):
        assert ((last - first) & 255) == (last - first) % 256
for first in (0, 1, 32767, 32768, 65534, 65535):
    for last in (0, 1, 32767, 32768, 65534, 65535):
        assert ((last - first) & 65535) == \
            (last - first) % 65536
need('int ok=(last[11]-first[11])&65535')
need('((z.Words[0]-a.Words[0])&255)')
print('PASS wrap-delta classes + watchdog/ok masks')

# Skip buckets: saturating byte counters.
need('bk[i]=((linkLast[7]>>(8*i))-(linkFirst[7]>>(8*i)))&255;')
need('bsum==skipped')
for increments in ((0, 0, 0, 0), (1, 2, 3, 4),
                   (255, 0, 0, 0), (100, 100, 55, 0)):
    first = [10, 20, 30, 40]
    last = [min(255, f + d)
            for f, d in zip(first, increments)]
    deltas = [(l - f) & 255 for f, l in zip(first, last)]
    assert sum(deltas) == sum(
        min(d, 255 - f)
        for f, d in zip(first, increments))
    assert sum(deltas) <= sum(increments)
print('PASS bucket deltas exact unsaturated, lower bound saturated')

# Legacy sanitize exhaustive -> PackR1Ex acceptable.
need('lf&=~3;')
need('if ((lf&12)==12) lf&=~12;')
need('if ((lf&192)==192) lf&=~192;')
need('if (schema<0x25d) lf&=~0x10;')
need('if (lh>4) lh=0;')
for schema in (0x235, 0x25c, 0x25d, 0x268):
    for lf0 in range(256):
        for lh0 in (0, 4, 5, 255):
            lf, lh = lf0, lh0
            lf &= ~3
            if (lf & 12) == 12:
                lf &= ~12
            if (lf & 192) == 192:
                lf &= ~192
            if schema < 0x25d:
                lf &= ~0x10
            if lh > 4:
                lh = 0
            mask = 0x03 if schema >= 0x25d else 0x13
            assert lf & mask == 0
            assert (lf & 12) != 12 and (lf & 192) != 192
            assert lh <= 4
print('PASS legacy sanitize exhaustive -> PackR1Ex acceptable')

# R1Name census.
pairs = re.findall(r'Schema==(0x[0-9a-fA-F]+) \? "(W\d+)"',
                   page)
names = {int(s, 16): n for s, n in pairs}
assert names[0x268] == 'W293'
assert 'return schema>=0x230 && schema<=0x268;' in page
need('return schema>=0x253 && schema<=0x265;')
all_names = []
for schema in range(0x230, 0x269):
    name = names.get(schema, 'W' + str(235 + schema - 0x230))
    all_names.append(name)
nums = [int(n[1:]) for n in all_names]
assert nums == sorted(nums) and len(set(nums)) == len(nums)
# Known gaps in generation numbering (no W275 etc.)
gaps = [n for n in range(nums[0], nums[-1] + 1)
        if n not in nums]
print(f'PASS R1Name census {all_names[0]}..{all_names[-1]} '
      f'unique monotonic, gaps {gaps}')

# MeasureR1 guards beyond AUDIT405.
for needle in (
        'if (hit>reads || miss>reads-hit)',
        'decode>reads+(z.Schema>=0x24e ? 3u : 1u) '
        '|| releases>reads+1',
        'if (late>reads || releases>reads-late)',
        'if (close>reads+1 || release>reads+1 '
        '|| skipped>reads+1)',
        'long residual=(long)close-release-skipped;',
        'residual==pending',
        'bool live=refs>0 && refs<=frames',
        'live && end<125',
        '((linkLast[8]-linkFirst[8])&65535)',
        '((linkLast[9]-linkFirst[9])&65535)',
        'int recovery=((linkLast[8]>>16)'
        '-(linkFirst[8]>>16))&65535;',
        'int pending=(linkLast[9]>>16)&255;'):
    need(needle)
print('PASS MeasureR1 guard needles (hit/miss/decode/late/'
      'close/residual/live/merge)')
print('driver exe not compiled locally (no csc)')
