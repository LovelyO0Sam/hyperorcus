# W278 results (offline only)

Not yet flashed or measured on hardware. Exposure locking and
latency effects are unproven.

## Build

- `W278.hex` SHA256:
  `54f1e6c697b5998759cace3a40d6623149a892b754816e456cd29548fdb215a1`
- Protocol/schema `0x0259`, configurator 1.59.
- Code pools: total 32 B free, max contiguous 12 B
  (W277: 94 B / 64 B).
- Branch-narrowing savings include `edge278` 4 B, `hw167_b2` 2 B.
- Key blocks: `deadline278` 288 B, `edge278` 32 B,
  `hw_arm_a` 315 B, `hw167_b2` 22 B (split dispatcher, W278 only).

## Verification

- Timing model: close 288, release 400, lead 1629 ticks
  (101.8 µs); synthetic 8000-beat late stream: close 7991,
  release 7978, skip 22, counter identity holds.
- Unicorn execution of the built image (`test_events278.py`):
  gate schedule writes CC3=400/CC4=288, returns phase2, counts
  the close, leaves vote state untouched; guard passes on-time
  close/release, skips and counts late gate close/release without
  rewriting CC3, and preserves continuous-mode release-ASAP
  rewrite; TX descriptors correct in all three modes; delivery
  page4 counter slots unchanged; schema `0x0259`.
- Historical rebuilds byte-identical to the committed hexes:
  W253 `89347224…`, W269 `097b15dc…`, W274 `9ef90f0d…`,
  W276 `5ef07de7…`, W277 `707cefd3…` (no git diff).
- Existing W276/W277 event tests pass.
- Driver: source-level changes only on this machine (no Windows
  `csc.exe`); `test_r1_w278.ps1` added for Windows verification.

## Known risks / open questions

- Release-to-frame latency L was measured in W234 at
  ≈100–105 µs with spread to ≈156 µs; if the spread is real,
  some frames will complete after the read and phase pinning
  will be partial. Lead is fixed at 101.8 µs in W278.
- W268 showed per-beat stop/start can collapse reporting to
  4 kHz; whether the gate timing avoids that on hardware is the
  main thing to check (release count ≈ beat count, INPUTLAB
  distribution).
- Close counter counts schedules issued, not writes completed;
  use `close − release − skip` to spot lost releases.
- Only 12 B max contiguous pool remains; further features need
  another reclaim round first.
