# AUDIT434 results

Interrupt interleave at every hw_advance boundary:
producer/cfg interrupts exact serialization;
nested advance can tear descriptor (200 censused)
but callers are ISR-side only. W293 unchanged,
pools 33B/8B. W273/W274/W276 do not flash.
