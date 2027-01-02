# AUDIT293 — NEXT phase sequence model (no firmware change)

Pure-test generation on W292 (protocol 0x0267, pools
37B/8B). Assembles recipe289.NEXT standalone with
ordinary_write/next_done stubs and sweeps mode
(continuous/gate/adaptive), phase 0-6, marker state,
pending U difference, poll parity, TARGET extremes.
Invariants: adaptive phase3 first marker captures
HW+41, sets marker 2, schedules TARGET/TARGET-252;
second captures HW+43, phase 0; 07:42 write phase
only on even poll with nonzero pending diff;
non-adaptive/phase!=3 goes ordinary_write unchanged.

Residuals: click ordering, probe receiver forwarding,
exposure. Not zero-bug, no hardware validation.
