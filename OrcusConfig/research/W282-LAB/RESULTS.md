# W282 results (offline only)

Not yet flashed or measured on hardware. Receiver forwarding
of zero-delta reports is unverified; exposure and restart
latency L remain unmeasured. This is not a zero-bug claim.

## Build

- `W282.hex` SHA256:
  `c0e2e8c0cbd1628f1d7781c60c0bca080edb39210c52319287beaa0db866d42e`
- Protocol/schema `0x025d`, configurator 1.64.
- Code pools: total 36B free, max contiguous 8B (W281:
  45B / 8B; idle wrapper funded by reclaim).
- Key blocks: `idle282` 44B, `edge281` 126B,
  `deadline281` 338B, `motion_hard` 174B, `hw_arm_a` 303B,
  `hw_arm_b` 398B, `hw167_run` 24B, `hw167_b2` 26B
  (body3 merged).

## Evidence

- Model: probe iff continuous + enabled + empty + depth0.
- Unicorn producer: enabled continuous empty depth0 sets the
  motion bit in the DMA byte and the queued sample, depth
  becomes 1, counter increments; disabled/gate/motion/lift/
  depth1/depth2 samples untouched and uncounted; counter
  65535 → 0 wraps.
- Unicorn cfg_set: W282 accepts LegacyFlags bit4, rejects
  bits0/1; W281 rejects bit4.
- Delivery page4 word6 = stall/reserved/probe counter;
  word7 buckets, word8/9 unchanged.
- Reclaim: motion_hard peripheral write sequence identical
  to W281 (24 writes, differential Unicorn). Dispatcher
  routes reply as W281.
- Historical rebuilds byte-identical: W253 `89347224…`,
  W269 `097b15dc…`, W274 `9ef90f0d…`, W276 `5ef07de7…`,
  W277 `707cefd3…`, W278 `54f1e6c6…`, W279 `072dae0b…`,
  W280 `d81c5a21…`, W281 `83f9fc68…`.
- Driver source synced; not compiled on Windows here,
  `test_r1_w282.ps1` added.

## Known risks / open questions

- Receiver/host may drop, coalesce or rate-limit zero-delta
  reports, or idle wake/report cadence may change. Default
  off; enable only to measure.
- Bit4 persists; switch the probe off before downgrading
  (older drivers reject it on readback).
- Adaptive sampling loses the missed-stage name (page4
  word6 repurposed); stage byte unchanged in RAM.
- Pool headroom is thin (36B / 8B max contiguous).
- All evidence is offline (model + Unicorn + rebuild diffs).
