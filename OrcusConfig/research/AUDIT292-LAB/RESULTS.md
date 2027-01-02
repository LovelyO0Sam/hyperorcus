# AUDIT292 results (offline only, no firmware change)

- W292 protocol 0x0267, pools 37B/8B unchanged.
- Primask/basepri pairing scan clean: every msr primask
  register was loaded by mrs primask in same allocation;
  basepri_max writes follow mrs basepri stock prologues.
- Branch-target and push/pop scans clean outside
  literal-pool allowlist.
- Residuals: click ordering, probe receiver forwarding,
  exposure. Not zero-bug, no hardware validation.
