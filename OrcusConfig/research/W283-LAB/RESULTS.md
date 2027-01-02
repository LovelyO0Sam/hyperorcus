# W283 results (offline only)

Not yet flashed or measured on hardware. Exposure and restart
latency L remain unmeasured; receiver forwarding of the
inherited idle probe remains unverified. This is not a
zero-bug claim.

## Build

- `W283.hex` SHA256:
  `f3bd5661b1dc9a7ed8aa10bbef4af79cf9ef59bc2159b1aad6937d9d999c90a3`
- Protocol/schema `0x025e`, configurator 1.65.
- Code pools: total 36B free, max contiguous 8B (same as
  W282; `hw_arm_b` still 398B).

## Evidence

- Model: HW+144/145 in the W283 arm epoch clear set, absent
  in W282; idle probe semantics inherited.
- Unicorn `hw_arm_b`: with HW+136..151 preset to 1..16,
  W283 leaves only drain HW+140..141 nonzero; stall and
  reserved are zero. W282 arm leaves stall=9/reserved=10
  carrying over.
- Unicorn producer: idle probe still fires only when
  enabled, default off.
- Historical rebuilds byte-identical: W253 `89347224…`,
  W269 `097b15dc…`, W274 `9ef90f0d…`, W276 `5ef07de7…`,
  W277 `707cefd3…`, W278 `54f1e6c6…`, W279 `072dae0b…`,
  W280 `d81c5a21…`, W281 `83f9fc68…`, W282 `c0e2e8c0…`.
- Driver source synced; not compiled on Windows here,
  `test_r1_w283.ps1` added.

## Known risks / open questions

- All W282 risks carry over (idle probe receiver behavior,
  downgrade bit4, adaptive stage name, thin pool).
- All evidence is offline (model + Unicorn + rebuild diffs).
