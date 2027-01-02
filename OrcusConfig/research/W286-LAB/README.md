# W286 — idle probe shift revert (protocol 0x0261)

Schema `0x0261`, configurator 1.70. Not verified on real
hardware; not a zero-bug claim. W276–W279 adaptive mode
remains do-not-flash. **Do not enable the idle probe on
W285** (see below); upgrade to W286 or stay on W284.

## What W285 got wrong

W285 claimed the W282/W284 idle probe checked the adaptive
bit and changed the config-word shift from 16 to 24. The
config word at HW+124 actually packs:

- HW+124: watchdog record counter (byte, wraps)
- HW+125: phase | gate — gate is word **bit15**
- HW+126: period | adaptive — adaptive is word bit23
- HW+127: gain

Shift 16 tests the gate bit, which already covers gate-only
and gate+adaptive (cfg_set8 enforces adaptive => gate), so
W282–W284 probed in continuous mode only, as documented.
Shift 24 tests bit7 of the HW+124 watchdog counter: on W285
the probe fires in gate/adaptive modes while the counter is
below 128 and is suppressed in continuous mode while it is
128 or above. The W285 test masked this by writing the
config bytes one offset low (`[phase|gate, period, 91, 0]`
at HW+124). Reproduced under Unicorn with the real layout
on both W284 (correct) and W285 (broken).

W286 restores shift 16 (`recipe284.producer` verbatim) and
bumps the schema so W285 is identifiable. The configurator
disables the idle-probe checkbox on schema 0x0260 and an
APPLY there clears bit4. Everything else is W284 verbatim:
merge barrier, buckets, lead, default-off probe. Pools
unchanged **38B/8B**.

Verification: `test_events286.py` (real config layout,
counter swept 0/1/127/128/200/255 across continuous /
gate-only / gate+adaptive, default-off, motion/lift/depth
untouched, W285 contrast, barrier inherited, historical
W253–W285 rebuilds byte-identical). Driver source synced;
not compiled on Windows here, `test_r1_w286.ps1` added.

`W286.hex` SHA256:
`b911f3218a6a21795fd12e38313f73c10592b6687297d9a98080b46b3bc2c6f0`
