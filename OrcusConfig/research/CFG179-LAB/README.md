# CFG179 — configurator 1.79 legacy readback sanitize (W292 firmware)

Configurator-only. legacy_load validates only the
NVM record complement and highDpi range, so a record
written by newer firmware (idle-probe bit4 persisted
before downgrading below W282) or corruption could
carry flags ParseR1 rejected, making the device
unreadable in the configurator. ParseR1 now sanitizes
the readback legacy word to the cfg_set-accepted
subset (clear bits0-1, downshift/deadzone value 3,
bit4 below schema 0x25d, highDpi>4 -> 0). PackR1Ex
write validation stays strict; APPLY rewrites the
cleaned value. W285 bit4 readback behavior unchanged.

Not compiled here; Windows `build_driver.py --v179`,
run `test_r1_v179.ps1`. Not zero-bug.
