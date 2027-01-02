"""CFG177 source assertions."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
src = (ROOT / 'h20-driver' / 'SensorLockPage.cs').read_text(encoding='utf-8-sig')
auto = (ROOT / 'h20-driver' / 'AutoRecovery.cs').read_text(encoding='utf-8-sig')
assert 'return c!=null && Schema==c.Schema' in src
assert 'Gate && Adaptive && !SensorCfg.FaultAdaptiveSchema(Schema)' in auto
print('PASS cfg177: SameR1 null guard + AutoRecovery adaptive fault clear')
