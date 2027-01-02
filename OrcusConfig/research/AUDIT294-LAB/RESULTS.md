# AUDIT294 results (offline only, no firmware change)

- W292 protocol 0x0267, pools 37B/8B unchanged.
- cfg_set8 exhaustive 131584 cases clean; stored word
  and legacy exact on accept, untouched on reject.
- Config-word shift tests: gate bit15 / adaptive bit23
  semantics hold for all mode/watchdog combinations.
- Page8/page4 field maps match driver indices.
- Residuals: click ordering, probe forwarding, exposure.
