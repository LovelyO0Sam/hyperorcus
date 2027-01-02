# W291 results (offline only)

Not flashed or measured on hardware. Not a zero-bug claim.

- `W291.hex` SHA256:
  `f37abed4fdfcf098e881e7a2a862e23015d4c70e4f26da69b1ac4717df50c035`
- Protocol/schema `0x0266`, configurator 1.76, pools 33B/8B.
- Bug: slim adaptive edge `push {r7}` / `pop {r7,pc}`
  returned to caller stack word (saved r0 in ISR) with
  sp+4, W276-W290 adaptive only.
- Fix: `push {r7,lr}`, same size, sp balanced.
- Unicorn: W290 contrast sp+4; adaptive edge sweep
  61440 cases U/center 80-105, TARGET 1448-1736,
  sp/r7 preserved; gate sweep 600 cases clean (audit).
- Historical rebuilds byte-identical W253-W290.
- Residual: click/wheel ordering, probe receiver
  forwarding unverified.
- Driver source synced; not compiled on Windows here.
