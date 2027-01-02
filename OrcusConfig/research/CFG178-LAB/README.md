# CFG178 — configurator 1.78 preset/probe enable fix (W292 firmware)

Configurator-only. SyncR1 tied preset and read-only
probe enable to rAdaptive.Enabled. Since CFG175
disabled the adaptive checkbox on W271-W290 fault
schemas (0x253-0x265), all four presets and the probe
were silently disabled there too, contradicting
CFG175 (adaptive preset fills gate-only) and killing
the read-only probe on W288-W290 where GET works.
CFG178 enables presets/probe from rEnable + schema
>=0x241 instead; adaptive checkbox/payload fault
block unchanged. Fault warnings
(dispatcher-dead W282-W287, adaptive-fault
W271-W290) now prepend in gate/continuous notes too,
not only adaptive. The v177 ps1 also carried stale
pre-CFG175 assertions (adaptive enabled, adaptive
payload bit on fault schemas); v178 ps1 fixes them.

Not compiled here; Windows `build_driver.py --v178`,
run `test_r1_v178.ps1`. Not zero-bug.
