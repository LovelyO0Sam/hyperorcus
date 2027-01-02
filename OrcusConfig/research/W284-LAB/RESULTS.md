# W284 results (offline only)

Not yet flashed or measured on hardware. Exposure and restart
latency L remain unmeasured; receiver forwarding of the
inherited idle probe remains unverified. This is not a
zero-bug claim.

## Build

- `W284.hex` SHA256:
  `b24f718dc8c3b4d7290f61f79a91a663f303418049c357e7a04d4e17b0932d32`
- Protocol/schema `0x025f`, configurator 1.66.
- Code pools: total 38B free, max contiguous 8B.

## Evidence

- Model: merge iff motion bit set and lift bit clear.
- Unicorn producer: depth2 empty/lift samples drop with
  barrier count 1 and spare XY untouched; motion merges
  (15,0) with merge counter 42; ssat extremes bounded;
  barrier counter saturates at 255; depth1 empty spare and
  idle probe (default off) unchanged.
- W283 contrast: the same empty sample merged (110,95).
- Unicorn arm_b: epoch clear intact (drain preserved).
- Historical rebuilds byte-identical: W253 `89347224…`,
  W269 `097b15dc…`, W274 `9ef90f0d…`, W276 `5ef07de7…`,
  W277 `707cefd3…`, W278 `54f1e6c6…`, W279 `072dae0b…`,
  W280 `d81c5a21…`, W281 `83f9fc68…`, W282 `c0e2e8c0…`,
  W283 `f3bd5661…`.
- Driver source synced; not compiled on Windows here,
  `test_r1_w284.ps1` added.

## Known risks / open questions

- Click-vs-merged-motion ordering remains open (no known
  button-state source); clicks themselves bypass merging.
- Empty spare at depth 1 can still be merged onto.
- Whether empty-sample XY is ever nonzero on hardware is
  exactly what the HW+145 counter will show.
- All W283 risks carry over (idle probe receiver behavior,
  downgrade bit4, thin pool).
- All evidence is offline (model + Unicorn + rebuild diffs).
