"""AUDIT318 fault-range cross-file consistency.

Every fault schema range must agree between
SensorLockPage and AutoRecovery, and IsR1 upper bound
must be the current schema 0x268 (W293).
"""
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
page = (LAB / 'h20-driver/SensorLockPage.cs').read_text(
    encoding='utf-8-sig')
auto = (LAB / 'h20-driver/AutoRecovery.cs').read_text(
    encoding='utf-8-sig')

# Adaptive guard/edge fault W271-W290.
assert 'schema>=0x253 && schema<=0x265' in page
assert 'Schema >= 0x253 && Schema <= 0x265' in auto
# Dispatcher fault W282-W287.
assert 'Schema>=0x25d && st.Cfg.Schema<=0x262' in page
assert 'Schema >= 0x25d && Schema <= 0x262' in auto
# Occupied fault W280-W292.
assert 'Schema>=0x25b && st.Cfg.Schema<=0x267' in page
assert 'Schema >= 0x25b && Schema <= 0x267' in auto
# Idle probe fault W285 only.
assert 'Schema != 0x260' in page or 'Schema!=0x260' in page
assert 'Schema == 0x260' in auto
# Current schema bound.
assert 'schema<=0x268' in page
assert 'Schema==0x268 ? "W293"' in page
print('PASS fault ranges consistent across driver files')
