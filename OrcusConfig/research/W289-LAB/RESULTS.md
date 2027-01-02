# W289 results (offline only)

Not flashed or measured on hardware. Not a zero-bug claim.

- `W289.hex` SHA256:
  `f9b2097a50ca4e9f4688df681c80624b8ceb153372eae2aac3dc2e236632d06d`
- Protocol/schema `0x0264`, configurator 1.73, pools 33B/8B.
- Unicorn: depth0 empty (100,-100) stored (0,0); depth0
  motion verbatim; depth0 lift zeroed; probe sets motion
  bit, zeroes sample XY, stores (0,0), counter increments;
  probe default-off/gate untouched; spare zeroing, merge
  onto zero base and barrier inherited; W288 contrast
  stored stale (100,-100) on first/probe paths.
- Dispatcher routes re-verified after merged ok/reply
  entries and split get dispatch: GET4/GET8/SET8/SET9
  route with schema 0x0264, unknown page rejects.
- Equivalent reclaim: guard/NEXT/DMA/END config-word
  shift tests, merge ldrsh narrow, idle base derivation,
  wrap r2 zero stores. Guard deadline block 334B (was
  338B); allocation cascade net pools 23B→33B.
- Historical rebuilds byte-identical W253–W288.
- Residual: click/wheel vs merged-motion report ordering
  still needs a button-state source or hardware check;
  receiver forwarding of probe reports unverified.
- Driver source synced; not compiled on Windows here.
