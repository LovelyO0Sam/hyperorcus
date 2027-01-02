# W285 — idle probe gate-bit fix (protocol 0x0260)

Schema `0x0260`, configurator 1.69. Not verified on real
hardware; not a zero-bug claim. W276–W279 adaptive mode
remains do-not-flash.

The W282 idle probe checked only the adaptive bit (config
word bit15), so gate-only mode (gate on, adaptive off) still
triggered the probe on empty depth-0 samples, contradicting
the documented continuous-only contract. Reproduced under
Unicorn on W284. cfg_set8 enforces adaptive => gate, so
checking the gate bit (word bit7) alone covers both modes at
identical code size (config-word shift 24 instead of 16).
Everything else is W284 verbatim: merge barrier, buckets,
lead, default-off probe. Pools unchanged **38B/8B**.

Verification: `test_events285.py` (continuous probes,
gate-only/gate+adaptive/default-off do not, W284 contrast,
barrier inherited, historical W253–W284 rebuilds
byte-identical). Driver source synced; not compiled on
Windows here, `test_r1_w285.ps1` added.

`W285.hex` SHA256:
`e4488893f8b4cdce6016d4e541cf12c094f8cb7e68456886c862bfb7aa19014b`
