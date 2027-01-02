# W280 — audit fixes B1/B2/B4/B5/B6 (protocol 0x025b)

W280 fixes the audit findings against W276–W279. Schema rises to
`0x025b` (configurator 1.61). It has **not** been verified on real
hardware; exposure and restart latency L are still unmeasured.
This is not a zero-bug claim.

**W276–W279 adaptive mode: do not flash / do not use.** The
adaptive guard late/wrapped paths branch through `adr r12,cont;
bx r12` with an even address, clearing the Thumb bit and taking
an INVSTATE fault (B1, reproduced under Unicorn on W279).

## Fixes

- **B1 (severe)** — both guard `adr` sites now `adds r12,#1`
  before `b inc82`. Verification also found the guard's
  `cbnz …,wrapped` / `cbz r3,ok274` entries exceed the cbz/cbnz
  +126 reach and Keystone silently truncates the offset (the
  wrapped entry landed mid-block in W276–W279); W280 routes them
  through trampolines. The split dispatcher's reject trampoline
  address is likewise scanned from the written image (branch
  narrowing shifts it; the standalone-assembly scan landed on
  the ok-get trampoline).
- **B2** — gate close compare 288 → **256**, so both segment
  publish budgets are 39 ticks (was 7 for release). A late gate
  segment no longer skips: the guard force-releases at
  capture+48 (capped to 96 into the next cycle) and returns
  phase3, so systematic lateness cannot leave the sensor paused
  forever.
- **B4** — gate-only Period is now the release-lead knob:
  `release = 1856 − 16·min(Period,92)`; Period 91 keeps the
  W278 default lead 101.8 µs, effective range 80–92
  (90.8–102.8 µs), >92 clamped in firmware. `sync_enter` forces
  U=91 in gate-only mode so Period no longer also moves the
  frame period; adaptive keeps the Period seed, continuous is
  unchanged. If L still starves frames, the B6 watchdog reopens
  the gate periodically instead of freezing.
- **B5** — gate counters now satisfy
  `close = release + skip + pending` at every step (pending
  HW+142 ∈ {0,1}; skip HW+82 counts only beats lost to recovery,
  detected at the next schedule; forced/reopen releases count as
  releases; gate wrapped/sentinel guard events no longer count
  as skips; arm resets HW+116/HW+82/HW+136/HW+138/pending to one
  epoch — note HW+136 merge count is now per-arm-epoch, the
  driver already shows deltas). Adaptive semantics unchanged
  (late/early votes, deadline events, vote invalidations).
  Identity is exact until the u16 skip counter wraps, then
  modulo 65536.
- **B6** — frame-progress watchdog: 64 consecutive non-motion
  gate beats (empty/invalid/lift) force a release-only reopen
  beat (CC3=320) and bump the HW+138 recovery counter, exposed
  via delivery page4 word8 high half; pending is exposed via
  word9 high half. A stationary mouse reopens every 64 beats
  and the recovery counter grows — by design harmless, and not
  by itself proof the sensor was paused.
- **B3** — no definition exists in the repository; not guessed.

## Pool

The fixes grow edge278 32 B → edge280 110 B and deadline278
288 B → deadline280 330 B. W280-only equivalence slimming funds
most of it: control242 r6=HW+64 narrow byte accesses (242→220),
arm_b CC table loop + SPIM stmia zeros (410→406 despite the
counter resets), stop_a table-driven zero loops (146→136),
motion_watch stock trampoline (466→458), arm_a2/stop_b2 stmia
zeros, and the dispatcher split into run core 34 B + run tail
24 B + get tail 28 B. Final pool: **38 B total free, max
contiguous 10 B**. The 64 B reclaim reserve is spent
(`reclaim_bytes=0` for W280).

## Verification

- `test_events280.py`: Python model (lead table, 39-tick
  budgets, sync_enter U selection, counter identity over
  normal/forced/reopen/lost-beat/arm/u16-wrap paths) plus
  Unicorn on the built image: B1 adaptive late/wrapped fault on
  W279 and return cleanly on W280 with HW+82 counting and the
  keep rewrite intact; B2 on-time/late-close/late-release/
  extreme-late force-release, systematic lateness, gate
  wrapped/sentinel uncounted, continuous ASAP unchanged;
  B4/B5/B6 edge lead knob + clamp, pending/lost-beat counting,
  63/64-beat watchdog boundary, motion clears streak; delivery
  page4 recovery/pending slots; dispatcher split
  reject/feed-fail/GET routes; arm_a failure; stop_c teardown.
- Historical images W253/W269/W274/W276/W277/W278/W279 rebuild
  byte-identical to the committed hexes (W279
  `072dae0b…e8489` unchanged).
- Existing W276/W277/W278/W279 event tests pass.
- Driver: source-level changes only on this machine (no Windows
  `csc.exe`); `test_r1_w280.ps1` added for Windows verification,
  including the W276–W279 adaptive do-not-flash warning and the
  gate-only lead payload.

## Build / test

```
.venv/bin/python build280.py
.venv/bin/python test_events280.py
```
