# W292 — delivery primask restore fix (protocol 0x0267)

W276 slimmed page4 delivery by dropping its mrs/cpsid
pair (snapshot_words masks interrupts itself) but kept
the trailing `msr primask,r7`, so r7 became the
caller's arbitrary value. The only caller is GET page4
with r7=4 (even, primask 0), so it was latent; any
odd r7 would mask interrupts on return. W292 drops the
msr (-4B); pools 37B/8B. Configurator 1.76, schema
0x0267. No mode behavior change.

Not hardware validated; not a zero-bug claim. Driver
exe not compiled here; Windows `build_driver.py --w292`,
run `test_r1_w292.ps1`.
