"""W285: idle probe gate-bit fix (schema 0x0260).

The W282 idle probe checked only the adaptive bit (config word
bit15), so in gate-only mode (gate on, adaptive off) an empty
depth-0 sample still triggered the probe, contradicting the
documented continuous-only contract. Reproduced under Unicorn
on W284: gate-only config probed (motion bit set, counter+1).

cfg_set8 enforces adaptive => gate (period byte >=128 requires
phase byte >=128), so checking the gate bit (word bit7) alone
covers both modes at identical code size: the idle wrapper
shifts the config word by 24 instead of 16. Everything else is
W284 verbatim, including the merge barrier and default-off
probe. Pools unchanged 38B/8B.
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
    return recipe284.producer(b, gate_check=True)
