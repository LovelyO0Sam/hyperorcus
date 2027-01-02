# AUDIT295 — DMA bounds / budgets / IRQ / counters (no firmware change)

Pure-test generation on W292 (protocol 0x0267, pools
37B/8B).

- DMA descriptor fragment (recipe289 DMA+LENGTH)
  assembled standalone, phase 0-7 x gate/adaptive:
  TX pointer+length always inside the 32B buffer at
  0x2fc0e800, length 1-7.
- Publish budgets per segment (guard capture+48):
  gate close 39 ticks, gate release 39 at Period 91
  but only 23 ticks (1.44 us) at Period 92 (clamp
  floor), 215 at Period 80; continuous phase1 199;
  adaptive marker 147 across TARGET 1448-1736. Late
  gate segments force-release in the guard, so the
  23-tick floor degrades to a counted late release,
  not a paused sensor. Hardware method: sample gate
  Period 92 vs 91 bucket deltas (late-release bucket)
  over evening peak; if bucket2 grows at 92, cap
  driver Period guidance at 91.
- NVIC literal inventory over all allocations: IPR421
  only in arm_b (set 0x20) / stop_b (restore saved),
  pend418, clear-pending421, ISER in motion_watch.
  TIMER130 priority untouched; SPI END 0x20 preempts
  stock BASEPRI 0x60 sections by design (W223).
- Counter widths: u32 reads/decode/close/release,
  u16 skip/merge/recovery/drain/probe (wrap 8.2s at
  8kHz worst case; 2s sampling deltas masked exact),
  saturating barrier/bucket bytes, watchdog u8.

Residuals: click ordering, probe forwarding, exposure.
Not zero-bug, no hardware validation.
