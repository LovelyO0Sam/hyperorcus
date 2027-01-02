# W292 results (offline only)

- W292.hex SHA256
  388cfefdcdb97ab835be81d42d2afd651ac87696cc452dded7ca91c500bf9a00
- Schema 0x0267, pools 37B total / 8B max contiguous.
- Delivery 44B, no msr; primask unchanged for r7
  0/1/4/5/0xFFFFFFFF, r7 preserved. W291 contrast:
  odd r7 returns primask 1, even r7 primask 0.
- Historical W253-W291 rebuilds byte-identical.
- Residual: click ordering, probe receiver forwarding.
