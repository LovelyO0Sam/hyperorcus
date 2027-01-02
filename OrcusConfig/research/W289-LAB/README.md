# W289 — empty first-sample and probe XY zeroing (protocol 0x0264)

Schema `0x0264`, configurator 1.73. Not verified on real
hardware; not a zero-bug claim. W276–W279 adaptive mode
remains do-not-flash; do not enable the idle probe on W285;
W282–W287 dispatcher routes are dead (upgrade to W288+).

W287 zeroed a non-motion spare at depth 1. Two empty-XY
paths remained: a depth 0 empty first sample was stored
verbatim, and the idle probe sets the motion bit on an
empty sample before enqueue, so its XY was stored verbatim
as a motion sample. W289 moves the non-motion XY zeroing
ahead of the depth split (first and spare both, same code
size) and zeroes the sample XY bytes in the idle wrapper
when it probes. After W289 no stored sample carries XY
from an empty frame: motion XY is verbatim, everything
else is zero by construction. The empty-sample XY
assumption is no longer load-bearing anywhere in the
producer.

Funding (equivalent, gen>=289 only): config-word shift
tests replace wide byte loads in guard/NEXT/DMA/END
(adaptive = word bit23, gate = bit15), merge `ldrsh`
narrow encodings, idle base derivation, wrap zero stores
through r2, merged ok-common+reply and okget/okctrl/fail
dispatcher entries, split get page dispatch, and a
dispatcher reserve carve keeping run+b2 contiguous.
Pools **33B/8B** (was 23B/8B; reclaim exceeds probe cost).

Verification: `test_events289.py` (depth0 empty/lift
zeroed, motion verbatim, probe zero + default-off/gate,
spare/merge/barrier inherited, W288 stale contrast,
dispatcher routes, schema, historical W253–W288 rebuilds
byte-identical). Driver source synced; not compiled on
Windows here, `test_r1_w289.ps1` added.

`W289.hex` SHA256:
`f9b2097a50ca4e9f4688df681c80624b8ceb153372eae2aac3dc2e236632d06d`
