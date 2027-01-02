# W279 — pool-space reclaim (protocol 0x025a)

W279 is a behavior-preserving reclaim generation on top of W278.
Gate / adaptive / continuous modes, timing constants, counters and
the wire layout are W278 verbatim; only the schema word rises to
`0x025a` (configurator 1.60, per-generation naming as in W277) so
the driver can name the image. It has **not** been verified on
real hardware yet.

W278 left 32 B of code pool with a 12 B maximum contiguous
fragment, too little for the driver-adjustable gate lead. W279
reclaims to **142 B total free with a 64 B maximum contiguous
block** (@0xe0867a8), funding the lead work next.

## Reclaim sources (all equivalence-preserving, W279 only)

1. **Branch narrowing with the cbz/cbnz matcher fixed.**
   recipe277's narrowing matched decoded branches by mnemonic but
   its decoded list excluded cbz/cbnz (they do not start with
   `b`), so every block containing a cbz/cbnz silently got no
   narrowing at all in W277/W278. Including them unlocks the
   in-range `b.w`/`b<cond>.w` sites left wide (hw_isr −16 B,
   hw_realign −12 B, control242 −8 B, hw_stop_a −8 B, ...).
   Narrowing only shrinks, so a branch proven in range in the
   wide form stays in range.
2. **Shared literal pool entries.** Keystone emits one 4 B literal
   per `ldr rX,=const` and never deduplicates; a constant loaded
   twice in one block wastes 4 B. Repeated loads now share one
   `.word` via PC-relative loads (hw_arm_b, stall208, hw_wrap,
   slew208, ...). Same register, same value, no flags either way.
3. **Narrow encodings**: `str.w`/`ldr.w` with a small offset,
   `ldr rX,=0xffffffff` as `mov.w rX,#-1` (drops the literal),
   `and #0xff/#0xffff` as uxtb/uxth (non-flag-setting both sides).
4. **Merged dispatcher.** W278 split hw167_b2 into feed tail /
   route head / body3 check (48 B total) only because no fragment
   fit the merged block; the reclaimed space fits the W277 merged
   form again (36 B), saving the two trampolines. Entry checks,
   register use and branch destinations are unchanged.
5. **Reclaim reserve held to the end** (W278 spent it on
   delivery), so the 64 B survives as one contiguous fragment.

Per-block size deltas vs W278 include hw_arm_b 422→410,
hw_isr 346→330, hw_realign 138→126, motion_watch 474→466,
stall208 164→156, control242 250→242, hw_stop_a 154→146,
hw_arm_a 315→311, hw_arm_a2 128→124, hw_advance 160→156,
slew208 306→302, cfg_set8 144→140, hw_wrap 104→100,
enqueue276 54→52, hw167_body 48→46, hw167_okcommon 12→10 and
the dispatcher 48→36; hw_start/hw_isr_p3/quiesce each grow 2 B
from literal-alignment placement. Net pool free 32 B → 142 B
(+110 B), maximum contiguous 12 B → 64 B.

## Equivalence evidence

- Every transformed block is verified at build time in
  `recipe279.share_tails`: original and rewritten op lists are
  assembled at a dummy address and their normalized instruction
  sequences must match exactly (branch targets mapped to
  instruction indices, literal loads mapped to the loaded value,
  `.w` suffixes stripped, intentional substitutions normalized
  back). A mismatch fails the build.
- Normalized per-block disassembly diff W278 vs W279
  (`test_events279.py`): 88 blocks identical; only `hw167_b2`
  (merged dispatcher), `hw167_body` (branch target renames
  body3 → merged b2) and `hw167_okcommon` (schema word) differ.
- Unicorn differential execution of both images on the same
  scenarios — gate schedule, guard late-skip vs continuous
  release-ASAP, delivery counters, getXY drain-merge, producer
  depth≥2 merge, consumer, dispatcher reject/feed-fail/GET,
  arm_a early failure, stop_c teardown writes — identical
  observable results.
- Historical images W253/W269/W274/W276/W277/W278 rebuild
  byte-identical to the committed hexes.
- Existing W276/W277/W278 event tests pass.

This is offline evidence only: not flashed, not measured on
hardware, and not a zero-bug claim. The gate timing risks from
W278 (restart-latency spread, possible 4 kHz collapse) are
unchanged and still open.

## Build / test

```
.venv/bin/python build279.py
.venv/bin/python test_events279.py
```

Pool after build: total 142 B free, max contiguous 64 B
@0xe0867a8; remaining fragments 24/18/10/8/8/4/2/2 B.
