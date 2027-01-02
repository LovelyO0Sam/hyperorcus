# Configurator 1.74 — sampling display robustness

Configurator-only; W289 firmware (protocol 0x0264) unchanged.
Not compiled on Windows here (no `csc.exe`); build with
`build_driver.py --v174`, then run `test_r1_v174.ps1`.
Not a zero-bug claim.

Fixes from the sampling-path audit:

- Merge-barrier delta was computed unmasked in continuous
  sampling, so an arm-epoch reset between the two delivery
  reads displayed a negative count. `BarrierDelta` masks to
  the saturating byte, consistent with the gate buckets.
- The barrier counter applies in every mode, but only
  continuous sampling displayed it. Gate sampling now shows
  it alongside recovery/buckets, adaptive sampling appends
  it to the merge counters (schema >= 0x25f, where the
  barrier exists).
- Adaptive gain note said 12 undecided polls reset the
  center U; since W274 stale keeps the learned center.
  Note split at schema 0x256.

Verification: `test_cfg174.py` source assertions plus
BarrierDelta model cases; ps1 reflection cases for
BarrierDelta epoch-reset/saturation/zero. W289 hex
unchanged.
