"""W286: idle probe shift revert (schema 0x0261).

W285 claimed the W282/W284 idle probe checked the adaptive bit
and changed the config-word shift 16 -> 24. That was wrong: the
config word at HW+124 packs HW+124 = watchdog record counter,
HW+125 = phase|gate (gate = word bit15), HW+126 = period|
adaptive (adaptive = word bit23), HW+127 = gain. Shift 16 tests
the gate bit, which already covers gate-only and gate+adaptive
(cfg_set8 enforces adaptive => gate), so W282-W284 probed in
continuous mode only, as documented. Shift 24 tests bit7 of the
HW+124 watchdog counter instead: on W285 the probe fires in
gate/adaptive modes while the counter is <128 and is suppressed
in continuous mode while it is >=128 (Unicorn, real config
layout). The W285 test masked this by writing the config bytes
one offset low ([phase|gate, period, 91, 0] at HW+124).

W286 restores shift 16 (recipe284.producer verbatim) and bumps
the schema so W285 is identifiable: do not enable the idle
probe on W285. Everything else is W284/W285 verbatim. Pools
unchanged 38B/8B. The regression test writes the real layout
and sweeps the HW+124 counter across its wrap.
"""
import recipe284

share_tails = recipe284.share_tails
consumer = recipe284.consumer
guard = recipe284.guard
install = recipe284.install
delivery = recipe284.delivery
TX = recipe284.TX
NEXT = recipe284.NEXT
AFTER_READ = []
IDLE_FLAG = recipe284.IDLE_FLAG
should_probe = recipe284.should_probe
barrier_action = recipe284.barrier_action


def producer(b):
    return recipe284.producer(b)
