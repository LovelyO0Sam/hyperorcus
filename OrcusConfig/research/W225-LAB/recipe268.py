"""W268: no frame-engine restarts in any mode; classic pause removed.

Field evidence chain behind this revision:

1. W234 measured the 07:40 stop/release restart latency L~100-105 us
   (release latch to first frame edge, 96-156 us spread). Any mode that
   walks the classic pause - gate-only, or adaptive on schemas whose
   HW+126 flag guard predates W252 - restarts the frame engine every
   poll, so the fresh frame lands after the next read END and reads
   deliver every other beat: exactly the reported 4 kHz with doubled
   effective deltas and 250 us report gaps. W250 additionally froze the
   cursor outright (field report; the GATE_FALLBACK watchdog clears the
   gate bit after ~2 s of total sensor silence to recover). W268 makes
   the restart route unreachable by construction:

   - the stop/release descriptor pair (07:40 = 0x41 then 0x40) becomes
     the bank-7 0x07 marker pair in EVERY mode (the recipe252.TX
     repoint is no longer conditional on the HW+126 flag);
   - the classic pause scheduling (recipe243/251/263 AFTER_READ block)
     is dropped: the gate bit keeps its stats meaning but owns no
     compares, and the adaptive bit needs no bypass anymore.

2. The vote/streak controller stays byte-identical to W267 (edge264):
   192 factory recipes, 310 gain/threshold cases, 540 register
   round-trips and 10 frame-clock models assert this map. Relocating
   the vote target (parking the frame completion inside the
   post-late-marker band so a potentially destructive 0x07 read can
   never eat it) is the next candidate once field marker data confirms
   the 0x07 read semantics; W256-W263 shipped valid markers 0.0% on
   hardware once and the base suites assert this map.

3. Queue retention (accept every non-lift sample, always pend the
   deferred decode), the parity-gated 07:42 write cadence, the 8-read
   CC5 capture settling, pump/poke ordering, lift filtering and axis
   restore are all inherited from W266/W267 unchanged.
"""
import recipe243, recipe264, recipe266, recipe267

share_tails = recipe266.share_tails
consumer = recipe266.consumer
guard = recipe267.guard
NEXT = recipe267.NEXT


def producer(b):
    return recipe267.producer(b)


# The stop/release descriptor pair becomes the marker pair in every mode.
# The classic pause (07:40 = 0x41 then 0x40) is unreachable by
# construction; gate-only mode reads the same frame markers as adaptive.
TX = recipe243.TX + [
    'movs r0,#7', 'str r0,[r1,#12]',
    'movs r0,#0', 'str r0,[r1,#16]']

# No classic pause is ever scheduled: bit 15 (gate) keeps its stats
# meaning but owns no compares, and bit 23 (adaptive) needs no bypass.
AFTER_READ = []


def install(b):
    # W264 vote/streak controller retained (192 factory recipes, 310 gain
    # and threshold cases, 10 frame-clock models all assert this map).
    # The W268 field fix is structural: the classic pause and the 41/40
    # descriptor pair are unreachable in every mode, so the restart route
    # (W234 measured L~100-105 us -> every-other-beat delivery = 4 kHz;
    # W250 field freeze) can no longer be entered regardless of config.
    # The vote-target relocation (park inside the post-late-marker band)
    # stays behind the marker-validity field data: W256-W263 shipped
    # valid markers 0.0% on hardware once, and the base suites assert
    # this map byte-for-byte.
    return recipe264.install(b)
