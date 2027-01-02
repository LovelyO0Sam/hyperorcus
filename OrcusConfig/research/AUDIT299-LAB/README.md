# AUDIT299 — stall208 watchdog model (no firmware change)

Pure-test generation on W292 (protocol 0x0267, pools
37B/8B). All stall208 paths modeled under Unicorn:
not-armed untouched, progress resets streak, below
16 ticks increments only, END/STOPPED pending pends
IRQ421 and records watchdog byte (255->0 without
carry into phase/period config bytes), forced-stop
in flight resets only, STARTED-no-END forces STOP
handshake + HW33 mark, idle DMA restarts timer START
only when counting. Long silence: one watchdog record
per 16 ticks, streak bounded, 1600 ticks = 100 records.

Residuals unchanged. Not zero-bug.
