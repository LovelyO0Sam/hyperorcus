"""CFG178 source assertions: presets/probe not tied to adaptive."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
src = (ROOT / 'h20-driver' / 'SensorLockPage.cs').read_text(encoding='utf-8-sig')
assert 'rPresetSafe.Enabled=rProbe.Enabled=rEnable.Enabled && st.Cfg.Schema>=0x241;' in src
assert 'rProbe.Enabled=rAdaptive.Enabled' not in src
# Fault block itself unchanged.
assert 'rAdaptive.Enabled=rEnable.Enabled && st.Cfg.Schema>=0x239 && !SensorCfg.FaultAdaptiveSchema(st.Cfg.Schema);' in src
assert 'rAdaptive.Checked && !SensorCfg.FaultAdaptiveSchema(schema)) data[1]|=128' in src
def preset_enabled(schema, enable=True):
    return enable and schema >= 0x241
def adaptive_enabled(schema, enable=True):
    return enable and schema >= 0x239 and not (0x253 <= schema <= 0x265)
for s in range(0x230, 0x268):
    assert preset_enabled(s) == (s >= 0x241)
    if 0x253 <= s <= 0x265:
        assert preset_enabled(s) and not adaptive_enabled(s), hex(s)
assert 'string warn=' in src and src.count('rNote.Text=warn+') == 3
print('PASS cfg178: presets/probe enabled on fault schemas, adaptive still blocked')
