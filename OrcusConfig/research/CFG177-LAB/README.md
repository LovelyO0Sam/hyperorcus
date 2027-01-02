# CFG177 — configurator 1.77 robustness (W292 firmware)

Configurator-only. SameR1(null) returns false instead
of NullReferenceException. AutoRecovery R1Payload
never sets adaptive bit on W271-W290 fault schemas
(defense in depth; restore already refuses there).
W292 firmware/protocol 0x0267 unchanged.

Not compiled here; Windows `build_driver.py --v177`,
run `test_r1_v177.ps1`. Not zero-bug.
