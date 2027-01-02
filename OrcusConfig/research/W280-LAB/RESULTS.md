# W280 results (offline only)

Not yet flashed or measured on hardware. Exposure and restart
latency L remain unmeasured; this is not a zero-bug claim.

**W276–W279 adaptive mode: do not flash / do not use** (B1
INVSTATE fault on the guard late/wrapped paths).

## Build

- `W280.hex` SHA256:
  `d81c5a21b7691374426b1bf4abab83fbd5f9486f2fc5bedd800faaf08bac7ea9`
- Protocol/schema `0x025b`, configurator 1.61.
- Code pools: total 38 B free, max contiguous 10 B (W279:
  142 B / 64 B; the audit fixes spend the reclaim reserve).
  Remaining fragments 10/8/8/4/4/2/2/2/2/2 B.
- Key blocks: `deadline280` 330 B, `edge280` 110 B,
  `control242` 220 B, `hw_isr` 338 B, `hw_arm_a` 311 B,
  `hw_arm_b` 406 B, `hw167_b2` 36 B, `hw167_run` 34 B +
  run tail 24 B + get tail 28 B.

## Fixes and evidence

- B1: `adr`+`adds r12,#1` at both guard sites; cbz/cbnz
  far-entry trampolines (wrapped/ok274 exceeded +126 reach and
  were silently truncated); dispatcher reject trampoline scanned
  from the written image. Unicorn: adaptive late (capture 380)
  and wrapped scenarios fault on W279, return on W280 with
  HW+82 incremented; keep rewrite CC3=444 intact.
- B2: close 256, both publish budgets 39 ticks; late close
  (capture 260 → force release CC3=308, phase3), late release
  (380 → 428), extreme late (1900 → 96); 10× systematic
  lateness still releases every beat; gate wrapped/sentinel
  events proceed uncounted; continuous late release ASAP
  unchanged.
- B4: lead table Period 80/91/92/93/105 → release
  576/400/384/384/384 (clamp at 92), Period 91 lead 1629 ticks
  = 101.8 µs unchanged; sync_enter gate-only forces U=91,
  adaptive uses the seed (source/model checked).
- B5: model identity `close = release + skip + pending` over
  normal/forced/reopen/lost-beat/arm-reset paths and the u16
  skip wrap (modulo thereafter); Unicorn edge pending/lost-beat
  counting; delivery page4 exposes recovery (word8 high) and
  pending (word9 high).
- B6: 63 non-motion beats stay normal, the 64th reopens
  (CC3=320, phase3, HW+138 +1); motion clears the streak;
  lift/invalid count toward the streak.
- B3: no definition in the repository; not guessed.
- Historical rebuilds byte-identical: W253 `89347224…`,
  W269 `097b15dc…`, W274 `9ef90f0d…`, W276 `5ef07de7…`,
  W277 `707cefd3…`, W278 `54f1e6c6…`, W279 `072dae0b…`.
- Existing W276/W277/W278/W279 event tests pass.
- Driver source synced (schema 0x25b/W280, gate lead knob,
  adaptive fault warning for 0x257–0x25a, sampling
  recovery/pending/identity display); not compiled on Windows
  here (no `csc.exe`), `test_r1_w280.ps1` added.

## Known risks / open questions

- L (07:40 restart latency) at U=91 is still unmeasured; if
  L ≥ ~117.8 µs frames starve between watchdog reopens. The
  lead knob (max 102.8 µs) plus the 64-beat reopen bound the
  failure to periodic recovery instead of a permanent freeze,
  but the exposure/frame behavior needs hardware measurement.
- Stationary mice trigger a watchdog reopen every 64 beats and
  grow the recovery counter; harmless by design, but the
  counter alone does not prove a pause occurred.
- HW+136 (producer merge) is now reset per arm epoch along with
  the other gate counters; the driver shows deltas.
- Pool headroom is thin again (38 B / 10 B max contiguous);
  further growth needs another reclaim round.
- All evidence is offline (model + Unicorn + rebuild diffs).
