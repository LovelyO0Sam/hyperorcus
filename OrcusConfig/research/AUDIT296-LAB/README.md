# AUDIT296 — cold boot / arm epoch / stop / mode guards (no firmware change)

Pure-test generation on W292 (protocol 0x0267, pools
37B/8B). Unicorn models with garbage RAM:

- hw_init selector 2 zeroes 208B, writes magic and
  INIT config (phase20/U90/gain1, gate/adaptive off,
  watchdog 0, mode0); other selectors leave state
  untouched, so warm paths rely on selector-2 having
  run at cold boot. Hardware method: power-cycle,
  read page8 before APPLY; config must read
  phase20/U90/gain1 and mode0. A warm-reset path that
  skips selector2 with retained RAM is the residual.
- arm_a rejects every nonzero mode and bad magic
  (mode-switch race guard; cfg_set likewise mode0-only,
  AUDIT294 exhaustive).
- arm_b epoch: reads/decode/close/release/skip/merge/
  recovery/pending/reason/stall/barrier/probe/buckets/
  depth/lift zero; config preserved except watchdog
  byte, legacy preserved, IPR421 saved+0x20. Survivors
  by design: TARGET HW+112 (learned center across
  arm), spare sample (depth0 overwrites pre-merge),
  drain counter HW+140 (sampling delta-masked).
- stop_c: mode/phase zero, diag HW+56..84 wiped.

Residuals: click ordering, probe forwarding, exposure,
warm-reset selector path. Not zero-bug.
