# W285 results (offline only)

Not flashed or measured on hardware; receiver forwarding of
the idle probe remains unverified. Not a zero-bug claim.

- `W285.hex` SHA256:
  `e4488893f8b4cdce6016d4e541cf12c094f8cb7e68456886c862bfb7aa19014b`
- Protocol/schema `0x0260`, configurator 1.69, pools 38B/8B.
- Unicorn: continuous probes (128, counter 8); gate-only and
  gate+adaptive do not (0, counter 7); default off does not;
  W284 contrast gate-only probed; merge barrier inherited.
- Historical rebuilds byte-identical W253–W284.
- Driver source synced; not compiled on Windows here.
