# W282 — Continuous Idle Stream probe (protocol 0x025d)

W282 adds a default-off idle-stream probe for continuous mode.
Schema rises to `0x025d` (configurator 1.64). It has **not**
been verified on real hardware; whether the receiver/host
forwards zero-delta reports is unknown. This is not a zero-bug
claim. W276–W279 adaptive mode remains do-not-flash (B1
INVSTATE fault, fixed in W280).

## Probe

LegacyFlags bit4 (`0x10`, persisted, default 0) enables the
probe. Only when all of these hold does anything change:

- continuous mode (gate bit clear),
- probe enabled,
- queue depth 0 at the producer,
- sample is valid, on-surface, empty (no motion/lift bits).

Then the DMA sample byte1 motion bit is set before the
producer copies it, so the stock callback receives a
zero-delta motion-flagged sample (empty report / keepalive
candidate), and the u16 probe counter at HW+146 increments
(arm-epoch reset, wraps). Motion, lifted, gate/adaptive and
queue-nonempty samples are never touched, so a real motion
sample can neither be overwritten nor merged away.

Risk: the receiver/host may drop, coalesce or rate-limit
zero-delta reports, or the probe may change idle wake/report
cadence. That is why it ships default-off behind an explicit
driver switch （空闲流探针（实验）). Downgrade note: bit4
persists in the legacy record; W281 and older drivers reject
it on readback, so switch the probe off before downgrading.
Firmware cfg_set accepts bit4 only on W282+; bits0/1 remain
rejected.

Exposure: delivery page4 word6 switches from HW word10
(HW+40..43 vote/missed-stage) to HW word36 (HW+144 stall
streak, HW+145 reserved, HW+146..147 probe counter). Sampling
shows the probe delta. Tradeoff: adaptive sampling no longer
shows the missed-stage name (stage byte unchanged in RAM);
buckets (word7), recovery/pending (word8/9) and config
(word10) are unchanged. Gate buckets, lead knob and the
64-beat watchdog are inherited from W281.

## Pool reclaim (equivalence-preserving, W282 only)

The 44B idle wrapper does not fit the W281 pool (45B / 8B)
without reclaim:

- `hw_advance`: GPIO/TIMER bases derived from the SPIM base.
- Controller: HW+127 cached in r3 (dead until return value).
- `hw_arm_a`: 0x2300e1ee/0x2300e1ec share one literal base;
  `hw_arm_a2`: 0x2300df78 derived from it, SPIM from GPIO.
- `hw_arm_b`: DMA base already in r1 reused for the SPIM
  0x73c/0x704 writes; GPIO derived from SPIM; arm epoch
  zeroing via an HW+136 base (merge/recovery, pending/reason,
  probe counter, buckets — stall streak HW+144 deliberately
  not cleared here; that is W283).
- `hw_stop_b`: 0x5f9a2000 derived from SPIM.
- ISR: TIMER derived from SPIM at write_end.
- Dispatcher: get tail split (page vs cfg-get), dead reject
  trampoline dropped, body3 word8 check merged into b2 with
  the magic compare folded to magic+10 (26B block).

Final pool: **36B total free, max contiguous 8B**.

## Verification

- `test_events282.py`: probe model, Unicorn producer (only
  continuous+enabled+empty+depth0 probes; motion/lift/gate/
  depth1/depth2 untouched; counter wraps), cfg_set bit4
  gating, delivery word6, motion_hard write-sequence
  differential vs W281, dispatcher routes, historical
  W253/W269/W274/W276/W277/W278/W279/W280/W281 rebuild
  byte-identical.
- Driver source synced (schema 0x25d/W282, idle checkbox
  default off, probe sampling); not compiled on Windows here
  (no `csc.exe`), `test_r1_w282.ps1` added.

## Build / test

```
.venv/bin/python build282.py
.venv/bin/python test_events282.py
```
