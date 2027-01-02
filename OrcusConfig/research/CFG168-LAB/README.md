# Configurator 1.68 — read-only register probe (PureSync item 8)

Configurator-only; W284 firmware (protocol 0x025f) unchanged.
Not compiled on Windows here (no `csc.exe`); build with
`build_driver.py --v168`. Not a zero-bug claim.

Reachability check first: in the current firmware path the
only dispatched GET pages are page 4 (delivery counters) and
page 8 (cfg words); the old diag4/5/6/7 snapshot blocks are
not allocated in this generation, so the probe reads exactly
pages 4 and 8 — no firmware change, zero pool cost.

「只读探针」button in the stats group: manual click only,
default off (never auto-runs, no polling), GET-only via a
`ProbePage` surface that rejects any page other than 4/8 and
any SET. Dumps both pages as 12 hex words each into the
stats label. Page 4 requires schema >= 0x24c (W264+).

Verification: `test_probe168.py` source assertions (pages
4/8 only, `Diag(page,false,null)`, no write/apply/timer in
the handler, single click entry). W284 hex unchanged.
