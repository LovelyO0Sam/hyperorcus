"""CFG175 source assertions: adaptive blocked on fault schemas."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
src = (ROOT / 'h20-driver' / 'SensorLockPage.cs').read_text(encoding='utf-8-sig')
assert 'FaultAdaptiveSchema(int schema) { return schema>=0x253 && schema<=0x265; }' in src
assert src.count('FaultAdaptiveSchema') >= 5
assert 'rAdaptive.Enabled=rEnable.Enabled && st.Cfg.Schema>=0x239 && !SensorCfg.FaultAdaptiveSchema(st.Cfg.Schema);' in src
assert 'rAdaptive.Checked && !SensorCfg.FaultAdaptiveSchema(schema)) data[1]|=128' in src
def fault(schema):
    return 0x253 <= schema <= 0x265
assert not fault(0x252) and fault(0x253) and fault(0x265) and not fault(0x266)
print('PASS cfg175: adaptive checkbox/preset/payload blocked on 0x253-0x265')
