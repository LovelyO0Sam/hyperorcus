# W291 — adaptive edge pop-return fix (protocol 0x0266)

Schema `0x0266`, configurator 1.76. Not verified on real
hardware; not a zero-bug claim. W276–W279 adaptive mode
remains do-not-flash; do not enable the idle probe on
W285; W282–W287 dispatcher routes are dead; W271–W290
adaptive is faulty (guard cbz fixed W290, edge pop
fixed here; upgrade to W291 for adaptive, continuous/
gate unaffected).

Adaptive edge sweep exposed a return fault: W276 slim
edge pushed only r7 (`push {r7}`) but exited with
`pop {r7,pc}`, so it returned to the caller's stack
word — saved r0 in the ISR push frame — with sp+4.
Gate edge returns via bx lr and continuous never calls
edge, so only adaptive was affected, from W276 through
W290. W291 pushes `{r7,lr}` at the same code size;
sp balances and r7 is preserved. Pools **33B/8B**.

Verification: `test_events291.py` (W290 pop-to-stack
contrast, adaptive edge sweep 61440 cases over kind/
center/endpoints/missed/stale/gain/balance/streak
extremes with U/center/TARGET bounded and sp/r7
preserved, schema, pools, historical W253–W290
rebuilds byte-identical). Driver source synced with
W271–W290 adaptive warning and AutoRecovery refusal;
not compiled on Windows here, `test_r1_w291.ps1` added.

`W291.hex` SHA256:
`f37abed4fdfcf098e881e7a2a862e23015d4c70e4f26da69b1ac4717df50c035`
