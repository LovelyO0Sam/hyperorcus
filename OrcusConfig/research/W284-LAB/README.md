# W284 — merge barrier (protocol 0x025f)

W284 adds a barrier to the producer merge (PureSync portable
item 4). Schema rises to `0x025f` (configurator 1.66). It has
**not** been verified on real hardware. This is not a zero-bug
claim. W276–W279 adaptive mode remains do-not-flash (B1
INVSTATE fault, fixed in W280).

## Audit conclusion on clicks

Click/wheel events never traverse the motion merge paths: the
sample DMA record carries only motion/lift flags + XY, and
button/wheel reporting is a separate stock path. A click
therefore cannot be swallowed or delayed by drain-merge or
the producer merge. The residual risk is ordering against a
merged motion report; closing it needs a known button-state
source, and none is documented in this repo, so it stays open.

## Change

The producer merge only rejected lift samples, so an empty
sample at depth >= 2 merged its (possibly stale) XY into the
spare. W284 merges only valid on-surface motion samples
(`(flags & 0x88) == 0x80`); incoming empty/lift samples at
depth >= 2 drop at the barrier and count in HW+145
(saturating byte, arm-epoch cleared, delivery word6 byte1,
shown in sampling). Depth 0/1 enqueue, consumer, drain merge
(token barrier already), the default-off idle probe and
gate/adaptive paths are unchanged.

Residual: a motion sample can still merge onto an empty
spare stored at depth 1 (XY base assumed zero; spare
replacement did not fit the code pool). If empty-sample XY
is always zero on hardware (unverified), behavior matches
W283 apart from the counter — the counter is how that gets
checked in the field.

Pool funding (equivalent, gen>=284 only): arm epoch strd,
arm_a2 stmia base reuse, watchdog halfword state compare +
narrow foreign tail, stall/ref/ISR/realign base derivations,
dispatcher feed tail merged into b2.

Pool: **38B total free, max contiguous 8B**.

## Verification

- `test_events284.py`: barrier model, Unicorn producer
  (empty/lift drop+count, motion merge, ssat extremes,
  counter saturation, depth1/idle unchanged), W283 contrast
  (empty XY merged), arm epoch intact, historical
  W253/W269/W274/W276/W277/W278/W279/W280/W281/W282/W283
  rebuild byte-identical.
- Driver source synced (schema 0x25f/W284, barrier sampling
  display); not compiled on Windows here (no `csc.exe`),
  `test_r1_w284.ps1` added.

## Build / test

```
.venv/bin/python build284.py
.venv/bin/python test_events284.py
```
