# W279 results (offline only)

Not yet flashed or measured on hardware. Behavior is intended to
be identical to W278; this is not a zero-bug claim.

## Build

- `W279.hex` SHA256:
  `072dae0b87c16cdd9f8bc70dfb444852de253ca2a47c8d6f634660061ece8489`
- Protocol/schema `0x025a`, configurator 1.60 (wire layout and
  modes unchanged from W278; schema rises for naming, W277
  precedent).
- Code pools: total 142 B free, max contiguous 64 B @0xe0867a8
  (W278: 32 B / 12 B; net reclaim +110 B). Remaining fragments
  24/18/10/8/8/4/2/2 B.
- Reclaim: branch narrowing with the cbz/cbnz matcher fixed
  (W277/W278 silently skipped every cbz-containing block),
  shared literal pool entries (Keystone never deduplicates),
  narrow memory encodings, `mov.w #-1` for `=0xffffffff`, merged
  dispatcher (48 B split → 36 B), 64 B reserve held to build end.
- Key blocks: `hw_arm_b` 410 B, `hw_isr` 330 B, `hw_realign`
  126 B, `motion_watch` 466 B, `hw167_b2` 36 B (merged),
  `deadline278` 288 B, `edge278` 32 B.

## Verification

- Build-time per-block equivalence: every transformed block's
  normalized instruction sequence (branch targets as instruction
  indices, literal loads as values) must match the original ops
  exactly, or the build fails (`recipe279.share_tails`).
- Semantic diff W278 vs W279 (`test_events279.py`): 88 blocks
  identical; only `hw167_b2` (merged dispatcher), `hw167_body`
  (target rename) and `hw167_okcommon` (schema) differ.
- Unicorn differential execution, W278 vs W279 same scenarios,
  identical observables: gate schedule (CC3=400/CC4=288, phase2,
  close counter, vote state untouched), guard on-time / gate
  late-skip / continuous release-ASAP, delivery page4 counters,
  getXY drain-merge (merge/token-stop/disarmed/wrap/saturation/
  single), producer depth≥2 merge + lift no-merge, consumer
  valid/promote, dispatcher reject / feed-arm failure / GET
  page4, arm_a magic-mismatch failure, stop_c teardown writes.
- Historical rebuilds byte-identical to the committed hexes:
  W253 `89347224…`, W269 `097b15dc…`, W274 `9ef90f0d…`,
  W276 `5ef07de7…`, W277 `707cefd3…`, W278 `54f1e6c6…`.
- Existing W276/W277/W278 event tests pass.
- Driver: source-level changes only on this machine (no Windows
  `csc.exe`); `test_r1_w279.ps1` added for Windows verification.

## Known risks / open questions

- All W278 gate risks carry over unchanged (restart-latency
  spread, possible reporting collapse to 4 kHz, fixed 101.8 µs
  lead). W279 only buys the pool space to make the lead
  driver-adjustable next; it does not change gate behavior.
- Equivalence evidence is offline (normalized disassembly +
  Unicorn scenarios), not hardware validation.
