# AUDIT291 results (offline only, no firmware change)

- W291 protocol 0x0266, pools 33B/8B unchanged.
- Branch-target scan: no conditional/cbz target lands
  mid-instruction outside literal-pool allowlist
  (hw_sync_enter, hw_sensor_reinit inspected manually).
- Push/pop scan: balanced outside stock/tail entries.
- cfg_set8 model sweep 15120 cases clean; drain-merge
  model sweep 384 cases clean. Prior audit sweeps:
  guard 19740, adaptive edge 61440, gate edge 600,
  continuous controller 27000, dispatcher malformed
  length/kind/page matrix, cfg_set full 41580,
  drain full 3200 — all clean after W290/W291 fixes.
- Residuals: click/wheel ordering and probe receiver
  forwarding need hardware method in README; exposure
  unmeasured. Not zero-bug, no hardware validation.
