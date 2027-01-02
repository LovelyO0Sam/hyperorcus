# W290 — adaptive guard phase0 cbz truncation fix (protocol 0x0265)

Schema `0x0265`, configurator 1.75. Not verified on real
hardware; not a zero-bug claim. W276–W279 adaptive mode
remains do-not-flash; do not enable the idle probe on
W285; W282–W287 dispatcher routes are dead (upgrade to
W288+); W271–W289 adaptive guard phase0 is faulty
(upgrade to W290 for adaptive; continuous/gate unaffected).

Guard adversarial sweep (phase/mode/capture/wrapped/
sentinel/CC differential W289 vs W288) exposed diffs
only at adaptive phase0 in-time. Root cause: the guard
in-time phase0 early-out used `cbz r3,ok_j` with ok_j
stubbing to ok274. cbz reaches only +126B forward and
ok_j sat behind the branch; Keystone silently truncated
the encoded offset instead of erroring. Since W271
(guard growth pushed ok274 out of cbz range) adaptive
phase0 in-time events landed mid-guard: W271–W278 in
the check274 route load, W280–W288 in the recovery
counter increment (HW+138 +1, skip HW+82 +1, CC
rewritten to capture+64 via keep_cont), W289 in
`adds r2,#1` storing stale r2 to HW+138. The classic
continuous/gate path used cmp/beq and was unaffected.

W290 replaces cbz+stub with `cmp r3,#0; beq ok274`,
same block size (deadline290 334B). Pools **33B/8B**
unchanged.

Verification: `test_events290.py` (phase0 adaptive
in-time counters/CC untouched, W289 stale contrast,
classic identical, full guard sweep 19740 cases with
200 diffs all adaptive phase0 in-time, schema, pools,
historical W253–W289 rebuilds byte-identical). Driver
source synced with W271–W289 adaptive warning and
AutoRecovery adaptive-restore refusal; not compiled on
Windows here, `test_r1_w290.ps1` added.

`W290.hex` SHA256:
`4eb17fb0d0775b50066ff62fd9da3638e9aa8dc88841ae520c7b846e8abc85d3`
