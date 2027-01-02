# W281 — gate skip reason buckets (protocol 0x025c)

W281 partitions the W280 gate skip total by cause. Schema rises
to `0x025c` (configurator 1.63). It has **not** been verified on
real hardware; exposure and restart latency L are still
unmeasured. This is not a zero-bug claim. W276–W279 adaptive
mode remains do-not-flash (B1 INVSTATE fault, fixed in W280).

## Buckets

A gate beat lost to recovery is counted as a skip (HW+82) at
the next schedule, as in W280, and now also into one saturating
byte bucket by the last late event recorded for that beat:

- HW+148 other — no late force-release recorded (lost to
  recovery / never published / phase 1).
- HW+149 late close — close segment (phase 2) late, guard
  force-released at capture+48.
- HW+150 late release — release segment (phase 3) late,
  force-released at capture+48.
- HW+151 extreme late — capture+48 > 1920, force-release
  capped to 96 into the next cycle.

The guard records the reason in HW+143 on the force-release
path only; it is cleared with pending at the release END, at
every schedule, and at arm (buckets reset in the same epoch).
A beat that completes moves no bucket, so bucket sum == skip
total until a bucket saturates at 255; after saturation the
sum is a lower bound. `close = release + skip + pending` is
unchanged. Adaptive/continuous behavior is W280 verbatim.

Exposure: delivery page4 word7 switches from HW word30
(HW+120..123) to HW word37 (buckets). Gate sampling shows the
four bucket deltas and whether their sum matches the skip
delta. Tradeoff: adaptive sampling loses the HW+121
first/second-address stage refinement (stage shows 地址/数据
without 首/末); the missed-stage byte HW+42 is unchanged.

## Pool reclaim (equivalence-preserving, W281 only)

Bucket growth (edge +16B, guard +8B, arm reset +4B) does not
fit the W280 pool (38B total / 10B contiguous) without reclaim:

- `motion_hard`: eleven SPIM register writes become a table
  loop (signed word offsets from SPIM+0x580; 0x304/0x500 stay
  explicit, in order). 184B → 174B. Differential Unicorn write
  sequence vs W280 is identical (this caught a signed-byte
  offset overflow in the first table draft).
- `hw_arm_a`/`hw_arm_b`/`hw_stop_a`/`hw_stop_c`: TIMER/SPIM/
  DPPIC bases derived from the base already in a register
  instead of extra literal loads; duplicate HW+116 zero store
  and duplicate final `movs r0,#1` dropped; HW+16 load shared
  between its two publisher writes.
- Dispatcher: unreferenced `hw_finish` trampoline and dead
  jcond skip dropped from the split run block; b2 split into
  feed/route/body3 blocks (W278 precedent) to fit fragments.

Final pool: **45B total free, max contiguous 8B**.

## Verification

- `test_events281.py`: bucket model (partition, identity,
  saturation, reason clearing), Unicorn guard reason recording
  (late close/release/extreme, 1920/1921 boundary, adaptive/
  continuous untouched), edge lost-beat bucketing for all four
  reasons + saturation, delivery word7, motion_hard write
  sequence differential vs W280, dispatcher split routes,
  historical W253/W269/W274/W276/W277/W278/W279/W280 rebuild
  byte-identical.
- Existing W279/W280 event tests pass.
- Driver source synced (schema 0x25c/W281, bucket sampling,
  adaptive stage degradation); not compiled on Windows here
  (no `csc.exe`), `test_r1_w281.ps1` added.

## Build / test

```
.venv/bin/python build281.py
.venv/bin/python test_events281.py
```
