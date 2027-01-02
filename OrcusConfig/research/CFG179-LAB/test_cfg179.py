"""CFG179 source assertions + sanitize model."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
src = (ROOT / 'h20-driver' / 'SensorLockPage.cs').read_text(encoding='utf-8-sig')
assert 'lf&=~3;' in src and 'if (schema<0x25d) lf&=~0x10;' in src
assert 'if (lh>4) lh=0;' in src
# Write path stays strict.
assert "(legacyFlags&(schema>=0x25d?0x03:0x13))!=0" in src
def sanitize(schema, lf, lh):
    lf &= ~3
    if lf & 12 == 12: lf &= ~12
    if lf & 192 == 192: lf &= ~192
    if schema < 0x25D: lf &= ~0x10
    if lh > 4: lh = 0
    return lf, lh
def valid(schema, lf, lh):
    return not (lf & (0x03 if schema >= 0x25D else 0x13)) \
        and lf & 12 != 12 and lf & 192 != 192 and lh <= 4
for schema in range(0x235, 0x268):
    for lf in range(256):
        for lh in (0, 4, 5, 255):
            a, b = sanitize(schema, lf, lh)
            assert valid(schema, a, b), (hex(schema), lf, lh)
            if valid(schema, lf, lh):
                assert (a, b) == (lf, lh)  # valid untouched
print('PASS cfg179: sanitize maps every legacy word into '
      'the accepted subset, valid words untouched')
