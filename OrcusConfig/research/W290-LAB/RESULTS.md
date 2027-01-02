# W290 results (offline only)

Not flashed or measured on hardware. Not a zero-bug claim.

- `W290.hex` SHA256:
  `4eb17fb0d0775b50066ff62fd9da3638e9aa8dc88841ae520c7b846e8abc85d3`
- Protocol/schema `0x0265`, configurator 1.75, pools 33B/8B.
- Bug: guard `cbz r3,ok_j` offset silently truncated by
  Keystone (cbz +126B max, ok274 ~184B away, stub behind
  branch). Adaptive phase0 in-time landed mid-guard
  since W271; W289 stored stale r2 to HW+138 and bumped
  skip HW+82. Continuous/gate classic path unaffected.
- Fix: `cmp r3,#0; beq ok274`, ok_j stub removed, same
  334B guard block.
- Unicorn guard sweep 19740 cases (phase 0-6, three
  modes, capture boundaries incl. 1616/1856/1920/1984/
  0xFFFFFFFF, wrapped, sentinel, CC values): 200 diffs
  vs W289, all adaptive phase0 in-time, W290 skip/
  recovery/CC untouched there.
- Historical rebuilds byte-identical W253-W289.
- Residual: click/wheel vs merged-motion report ordering
  still needs a button-state source or hardware check;
  receiver forwarding of probe reports unverified;
  other cbz/cbnz sites in current image listed and
  targets inspected (only guard site truncated).
- Driver source synced; not compiled on Windows here.
