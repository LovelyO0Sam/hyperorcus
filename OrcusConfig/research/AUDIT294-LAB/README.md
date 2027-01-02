# AUDIT294 — config word / cfg_set / sampling map (no firmware change)

Pure-test generation on W292 (protocol 0x0267, pools
37B/8B). Exhaustive cfg_set8 byte sweeps under Unicorn
(phase x period 65536, gain-byte x legacy 65536, high
and mode-state 256 each; 131584 cases): accept model,
stored config word (watchdog byte zeroed, phase|gate,
period|adaptive, gain|run) and legacy halfword exact,
reject leaves prior state untouched. Config-word shift
semantics verified: gate = word bit15 (lsls #16 sign,
or second lsls #8), adaptive = bit23 (lsls #8 sign),
watchdog byte0 never consulted by mode tests (the
W285 class). Sampling page8/page4 tables read from the
image match driver index semantics field by field.

Residuals: click ordering, probe receiver forwarding,
exposure. Not zero-bug, no hardware validation.
