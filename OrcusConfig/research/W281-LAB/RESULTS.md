# W281 results (offline only)

Not yet flashed or measured on hardware. Exposure and restart
latency L remain unmeasured; this is not a zero-bug claim.

## Build

- `W281.hex` SHA256:
  `83f9fc68eb4fa5902326ad9b402c8cebe8b4cbc4c976f2c293c210c2deeb9985`
- Protocol/schema `0x025c`, configurator 1.63.
- Code pools: total 45B free, max contiguous 8B (W280:
  38B / 10B; bucket growth funded by reclaim below).
- Key blocks: `edge281` 126B, `deadline281` 338B,
  `motion_hard` 174B, `hw_arm_a` 307B, `hw_arm_b` 402B,
  `hw167_run` 30B, `hw167_b2` 20B + body3 8B + feed 12B.

## Evidence

- Model: bucket sum == skip and
  `close = release + skip + pending` over normal, forced,
  lost-beat (all four reasons), reason-leak, arm-reset and
  saturation paths; saturated bucket sum is a lower bound.
- Unicorn guard: late close (capture 260) reason 1 / CC3 308,
  late release (380) reason 2 / 428, extreme (1900) reason 3 /
  96, boundary capture 1872 → reason 1 / 1920 and 1873 →
  reason 3 / 96; on-time, adaptive and continuous paths leave
  the reason byte untouched.
- Unicorn edge: lost beat increments exactly the recorded
  reason bucket plus the skip total, clears pending/reason for
  the new beat; bucket at 255 saturates while skip still
  counts; fresh beat moves no bucket; watchdog reopen and
  lead knob inherited.
- Delivery page4 word7 = buckets HW+148..151; word8/9
  (recovery/pending) unchanged.
- Reclaim: motion_hard peripheral write sequence identical to
  W280 (24 writes, differential Unicorn; first table draft had
  signed-byte offset overflow for 0x740/0x708, caught here and
  fixed by rebasing to SPIM+0x580 with explicit tail writes).
  Dispatcher split routes reply as W280.
- Historical rebuilds byte-identical: W253 `89347224…`,
  W269 `097b15dc…`, W274 `9ef90f0d…`, W276 `5ef07de7…`,
  W277 `707cefd3…`, W278 `54f1e6c6…`, W279 `072dae0b…`,
  W280 `d81c5a21…`.
- Existing W279/W280 event tests pass.
- Driver source synced; not compiled on Windows here,
  `test_r1_w281.ps1` added.

## Known risks / open questions

- Buckets are saturating bytes: after 255 lost beats of one
  cause in an arm epoch the bucket sum undercounts the skip
  total (driver labels it a lower bound). The u16 skip total
  and identity remain exact (modulo u16 wrap as in W280).
- Adaptive sampling stage loses first/second-address
  refinement (page4 word7 repurposed); missed-stage byte
  unchanged.
- Pool headroom is thin (45B / 8B max contiguous); further
  growth needs another reclaim round or block splits.
- All evidence is offline (model + Unicorn + rebuild diffs).
