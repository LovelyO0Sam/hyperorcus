# Configurator 1.67 — preset cards (PureSync item 5)

Configurator-only; W284 firmware (protocol 0x025f) unchanged.
Not compiled on Windows here (no `csc.exe`); build with
`build_driver.py --v167`. Not a zero-bug claim.

The single "fill recommended values" button becomes four
preset cards in the stats group, all fill-only (APPLY writes),
schema-gated at 0x241 like the old preset, all forcing the
idle probe off and leaving the takeover switch and advanced
fields untouched:

| Card | Gate | Adaptive | Phase | U | Gain | Run |
|---|---|---|---|---|---|---|
| 连续稳妥 continuous steady | off | off | 20 | 91 | 2 | 24 |
| 自适应建议 adaptive recommended | on | on | 20 | 91 | 2 | 24 |
| 门控默认 gate default lead | on | off | 20 | 91 | 2 | 24 |
| 门控保守 gate conservative lead | on | off | 20 | 88 | 2 | 24 |

U88 releases earlier (more lead, more late-frame tolerance,
less settling). Stats group grows 36px; auto-recovery row
moves down accordingly.

Verification: `test_presets167.py` parses the preset table
from C# source (no drift), checks ranges/adaptive=>gate and
fill-only/idle-off/schema-gate source assertions. W284 hex
rebuild unchanged (`b24f718d…`).
