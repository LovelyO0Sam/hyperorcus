# AUDIT292 — primask/basepri pairing scan (no firmware change)

Pure-test generation on W292 (protocol 0x0267, pools
37B/8B). Scans every allocation for mrs/msr primask and
basepri pairing: each msr primask register must be the
register an mrs primask loaded in the same allocation
(the W292 delivery class), basepri_max writes must
follow an mrs basepri in stock-clone prologues.
Also re-runs branch-target and push/pop scans.

Residuals unchanged: click/wheel ordering, probe
receiver forwarding, exposure — hardware methods in
AUDIT291 README. Not zero-bug, no hardware validation.
