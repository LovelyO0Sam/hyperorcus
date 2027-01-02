"""W283: stall streak arm-epoch reset (schema 0x025e).

W281/W282 arm resets pending/reason (HW+142/143), probe
counter (HW+146) and skip buckets (HW+148..151) in one epoch,
but not the stall streak HW+144 / reserved HW+145: a streak
built up before a stop/arm cycle carried over, so the
64-beat watchdog could reopen the gate early in the new
epoch. W283 clears HW+144..145 in the same arm epoch
sequence (one extra halfword store via the HW+136 base).
Everything else is W282 verbatim, including the default-off
idle-stream probe.
"""
import recipe282

share_tails = recipe282.share_tails
consumer = recipe282.consumer
guard = recipe282.guard
install = recipe282.install
producer = recipe282.producer
delivery = recipe282.delivery
TX = recipe282.TX
NEXT = recipe282.NEXT
AFTER_READ = []
IDLE_FLAG = recipe282.IDLE_FLAG
should_probe = recipe282.should_probe


def arm_epoch_clears(gen):
    """HW offsets zeroed by the arm epoch sequence."""
    base = [116, 82, 136, 138, 142, 143, 146, 147,
            148, 149, 150, 151]
    if gen >= 283:
        base += [144, 145]
    return sorted(base)
