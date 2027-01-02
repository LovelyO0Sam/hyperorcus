# CFG175 — configurator 1.75 adaptive fault block (W291 firmware)

Configurator-only. W271–W290 adaptive guard/edge faults
were warned in notes and refused by AutoRecovery, but
manual APPLY could still set the adaptive bit on those
schemas. CFG175 disables the adaptive checkbox on
schema 0x253–0x265, adaptive preset fills gate-only
there, and R1Payload never sets the adaptive bit there
(MatchesR1 ignores the checkbox on faulty schemas).
Continuous/gate unchanged; W291+ adaptive unchanged.

Not compiled on Windows here; build
`build_driver.py --v175`, run `test_r1_v175.ps1`.
Not a zero-bug claim.
