# W283 — stall streak arm-epoch reset (protocol 0x025e)

W283 clears the stall streak HW+144 (and reserved HW+145) in
the arm epoch reset. Schema rises to `0x025e` (configurator
1.65). It has **not** been verified on real hardware. This is
not a zero-bug claim. W276–W279 adaptive mode remains
do-not-flash (B1 INVSTATE fault, fixed in W280).

## Change

W281/W282 arm resets close/release/skip/recovery/pending/
reason, the probe counter and the skip buckets in one epoch,
but not HW+144/145: a stall streak built up before a stop/arm
cycle carried over, so the 64-beat watchdog could reopen the
gate early in the new epoch. W283 adds one halfword store to
the HW+136-base epoch sequence (`strh r0,[r2,#8]`), clearing
HW+144..145 with the rest. The watchdog boundary therefore
re-counts from zero after every arm.

Everything else is W282 verbatim: gate buckets, lead knob,
and the default-off Continuous Idle Stream probe (receiver
forwarding still unverified; switch it off before
downgrading past W282).

Pool: **36B total free, max contiguous 8B** (unchanged; the
extra halfword store is absorbed by branch narrowing in
`hw_arm_b`, still 398B).

## Verification

- `test_events283.py`: epoch model, Unicorn `hw_arm_b`
  (HW+136..151 preset nonzero; W283 clears stall/reserved
  with pending/reason/probe/buckets, drain HW+140 untouched;
  W282 arm carries stall/reserved over), idle probe
  inherited default-off, historical
  W253/W269/W274/W276/W277/W278/W279/W280/W281/W282 rebuild
  byte-identical.
- Driver source synced (schema 0x25e/W283); not compiled on
  Windows here (no `csc.exe`), `test_r1_w283.ps1` added.

## Build / test

```
.venv/bin/python build283.py
.venv/bin/python test_events283.py
```
