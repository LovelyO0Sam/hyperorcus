# AUDIT291 — consolidated adversarial audit (no firmware change)

Pure-test generation on W291 (protocol 0x0266, pools
33B/8B). No firmware, driver, or protocol change.

Coverage in `test_audit291.py`:
- Branch-target scan of every allocation: conditional
  branches/cbz/cbnz landing mid-instruction or on
  adds/str* mid-sequence are flagged (the W290 guard
  cbz truncation class); literal-pool desync sites are
  allowlisted by allocation.
- Push/pop balance scan: every allocation's push/pop
  register sets compared (the W291 edge pop class);
  stock clones and tail entries allowlisted.
- cfg_set8 model sweep, drain-merge model sweep,
  continuous controller sweep, gate edge sweep
  (see RESULTS for case counts).

Residuals and hardware verification:
- Click/wheel vs merged-motion ordering: clicks bypass
  merge paths, ordering against a merged report needs
  a button-state source (none documented). Hardware
  method: wired 8k, Raw Input capture with timestamps,
  scripted click during fast circular motion with
  queue backlog induced by host stall; check click
  report order vs merged motion delta sign/magnitude
  and that no click is lost/duplicated across 1000
  trials per mode (continuous/gate/adaptive).
- Idle-probe receiver forwarding: wired vs receiver
  Raw Input idle report rate with probe on/off.
- Exposure/frame-lock effect: not measured offline.

Not a zero-bug claim; no hardware validation.
