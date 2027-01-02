# W287 — empty spare XY zeroing (protocol 0x0262)

Schema `0x0262`, configurator 1.71. Not verified on real
hardware; not a zero-bug claim. W276–W279 adaptive mode
remains do-not-flash; do not enable the idle probe on W285.

W284's merge barrier drops incoming empty/lift samples at
depth >= 2, but a motion sample could still merge onto an
empty spare stored at depth 1, adding its XY base, which
was assumed zero but never verified. W287 zeroes the XY of
a non-motion sample when it is stored as the spare, so the
merge base is zero by construction. Motion samples are
stored verbatim; lift at depth 1 is still dropped; depth 0
first-sample, consumer and drain paths are unchanged (an
empty first sample still relies on the stock callback
ignoring XY when the motion bit is clear — recorded in
RESULTS, not assumed away).

Funding (equivalent, gen>=287 only): enqueue/idle tail
branches use narrow encodings, targets verified by
disassembly in the test. Pools **25B/8B** (was 38B/8B; the
zeroing costs 12B and allocation cascade the rest).

Verification: `test_events287.py` (depth1 empty zeroed,
motion verbatim, lift dropped, merge onto zeroed spare,
W286 stale-base contrast, barrier/probe inherited, narrow
branch targets, historical W253–W286 rebuilds
byte-identical). Driver source synced; not compiled on
Windows here, `test_r1_w287.ps1` added.

`W287.hex` SHA256:
`a6193f039b95a02737f55817fe2e4a870f099544aada47f35ed3326b114c47bc`
