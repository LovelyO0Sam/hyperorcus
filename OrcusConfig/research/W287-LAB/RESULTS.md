# W287 results (offline only)

Not flashed or measured on hardware. Not a zero-bug claim.

- `W287.hex` SHA256:
  `a6193f039b95a02737f55817fe2e4a870f099544aada47f35ed3326b114c47bc`
- Protocol/schema `0x0262`, configurator 1.71, pools 25B/8B.
- Unicorn: depth1 empty spare (100,-100) stored as (0,0)
  with flags preserved; depth1 motion verbatim; depth1
  lift dropped; depth2 motion merges onto the zeroed spare
  as incoming-only (5,7); W286 contrast merged onto the
  stale base (105,-93); barrier and idle probe inherited;
  narrow branch targets verified by disassembly.
- Historical rebuilds byte-identical W253–W286.
- Residual: depth0 empty first sample XY is not zeroed;
  whether the stock callback ignores XY when the motion
  bit is clear is unverified on hardware. Field check:
  barrier counter HW+145 growth shows empty samples reach
  depth>=2; a host-side zero-delta report stream with the
  probe off and mouse still would indicate empty XY is
  being delivered.
- Driver source synced; not compiled on Windows here.
