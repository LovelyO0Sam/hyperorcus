# W288 results (offline only)

Not flashed or measured on hardware. Not a zero-bug claim.

- `W288.hex` SHA256:
  `0f1886a8ae708f5c825b2aa823e0cbd1bc6987eb66182b897b1ef64a77bc7245`
- Protocol/schema `0x0263`, configurator 1.72, pools 23B/8B.
- Bug: W282–W287 b2 left r7 = magic+page; GET page4/page8
  rejected, SET page8/9/15 passed to stock, only page10
  feed routed. Found by adversarial dispatcher review
  (r7 lifetime across b2/run/get/tail), reproduced by
  Unicorn route tracing on W282 and W287 against W281.
- Fix: restore `subs r7,r7,#magic` in b2 (+2B, b2 36B).
  W288 routes GET4→delivery, GET8→cfg_get, SET8→cfg_set,
  SET9/SET15→sensor_reinit tail, feed/reject/word8
  unchanged; replies and schema word verified.
- Historical rebuilds byte-identical W253–W287.
- Residual: page15 route verified to the reinit tail; the
  harness faults later on an unmapped peripheral write
  inside stop_c, after the route decision. Empty
  first-sample/probe XY residuals from W287 remain open.
- Driver source synced (incl. AutoRecovery refusal for
  W282–W287 dispatcher-fault schemas); not compiled on
  Windows here.
