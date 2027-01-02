"""W270: a late phase is rescued in-period, never published expired.

W269 removed the deadline guard's abort cascade, but the guard still only
*counted* a late auxiliary phase (recipe269 count269) and hw_advance then
published the compare value anyway. On the nRF54H20 TIMER a compare whose
value the counter has already passed does not fire until the next period
(CC2 clear, ~1997 ticks), so one chronically late transition stretches
the whole phase chain to two beats: motion reads at exactly 4 kHz with
very low jitter, matching the field INPUTLAB capture (3958.6/s, median
interval 0.250 ms, IQR 0.002 ms) even with the abort gone. The tight
windows are structural: marker address -> dummy is 252 ticks minus the
1-byte transfer, and at TARGET=1808 (vote clamp +5*36) the late dummy
END leaves only ~158 ticks before the next CC0=32 must be published.
ISR entry delay (PRIMASK sections such as slew208, deferred decode,
RF/config traffic) plus the guard's own 8-read CC5 capture poll can eat
either window every cycle, and once a dummy slips a full period the
wrap lands inside an auxiliary phase every cycle, so the two-beat
rhythm self-sustains exactly like the W268 abort lock did.

W270 keeps W269's non-aborting guard and adds the missing rescue:

- Late auxiliary phase (capture stamp + 48 already past the compare):
  rewrite that compare to stamp+64, capped at 1920, before hw_advance
  publishes it. The phase fires ~4 us late inside the same period
  instead of one period late; the following transition re-checks its
  own window, so a single slow ISR no longer cascades. HW+82 still
  counts the event.
- Wrapped auxiliary END (sticky CC2 wrap): W269 only retargeted CC0
  and published the auxiliary compare as-is; if that compare was
  already expired in the new period it slipped a full period. W270
  runs the same late check (and rescue) for the auxiliary compare.
  A 1616 sentinel capture is not trusted for a rewrite; the nominal
  compare is published unchanged, as in W269.
- The vote TARGET clamp tightens from +/-5 to +/-3 (TARGET at most
  1736 instead of 1808): at the old clamp end the late dummy END
  left only ~158 ticks before the next CC0 publish deadline, and
  the logic model shows the rescued chain still cannot fit one
  period there under chronic ISR delay. Phase 0 keeps the W269
  CC0 rescue (stamp >= 1920 or wrapped retargets CC0 to 96 /
  stamp+96), which already covers the publish-crossing case.

Extreme lateness (stamp beyond ~1856 for an auxiliary phase) still
caps at 1920 and can slip that one cycle; it no longer locks, because
the next cycle's transitions are rescued independently. Everything
else is inherited from W269 byte-for-byte: marker pair in every mode
(no 07:40 stop/release), vote map, queue retention,
parity-gated 07:42 writes, 8-read CC5 settling, pump/poke, lift
filtering, axis restore and the ref208 SOF self-seed.
"""
import recipe266, recipe267, recipe268

share_tails = recipe266.share_tails
consumer = recipe266.consumer
producer = recipe267.producer
NEXT = recipe267.NEXT
TX = recipe268.TX
AFTER_READ = []
def install(b):
    # W264 vote/streak controller with the TARGET offset clamp
    # tightened to +/-3 (TARGET <= 1736); see module docstring.
    import recipe264
    return recipe264.install(b, clamp=3)


def guard(b, route):
    # Legacy feature-detection names, as in W269: fixtures probe
    # 'abort263'/'deadline256' presence; the abort semantics stay gone.
    b.code('abort263', ['bx lr'])
    b.code('deadline256', ['bx lr'])
    # r1 SPIM, r3 next phase, r4 HW, r6 sticky wrap for auxiliary ENDs.
    # Same skeleton and register contract as the W269 guard.
    rescue=b.code('rescue270',[
        'cmp r0,#512','bhi near_end','adds r0,#96','b set',
        'near_end:','cmp r0,#1920','blo done','movs r0,#96',
        'set:','str r0,[r5,#0x540]',
        'done:','bx lr'])
    return b.code('deadline270',[
        'cmp r3,#3','bhi ok270',
        'ldr r5,=0x5f9a3000','ldr r2,[r5,#0x554]','movs r0,#1','str r0,[r5,#84]','dsb sy',
        # Wait a bounded number of peripheral reads for the cross-domain
        # capture. CC5 is idle between probes, with END unsubscribed.
        'movs r0,#8','mov r12,r0',
        'poll:','ldr r0,[r5,#0x554]','cmp r0,r2','bne ready',
        'subs.w r12,r12,#1','bne poll',
        'ready:','ldrb r2,[r4,#126]','cmp r2,#128','blo classic',
        'cbnz r6,wrapped','ldr r2,[r5,#0x148]','cbnz r2,wrapped',
        # Stamp at/after 1920: phase 0 keeps the W269 CC0 rescue to
        # 96; an auxiliary phase takes the wrapped late check below
        # and is rescued in-period where possible instead of being
        # published expired.
        'cmp r0,#1920','blo in_time','cbnz r3,wrapped',f'b.w #{rescue:#x}',
        'in_time:','cbz r3,ok270','cmp r0,#1616','beq count270',
        'ldrb r2,[r4,#1]','cbz r2,check270',
        'movw r2,#1616','str r2,[r5,#0x554]',
        'check270:',f'ldr r2,={route:#x}','ldrb r2,[r2,r3]','add r5,r2',
        'ldr r2,[r5,#0x540]','adds r0,#48','cmp r0,r2','bls ok270',
        'ldrb r2,[r4,#126]','cmp r2,#128','blo ordinary','b late270',
        'ordinary:','cmp r3,#3','beq release','cmp r3,#1','mov.w r3,#0',
        'it eq','strbeq r3,[r4,#80]','bx lr',
        'release:','cmp r0,#1856','it ls','strls r0,[r5,#0x540]','bx lr',
        # Late auxiliary phase: count it, then move the compare to
        # stamp+64 (cap 1920) so it fires this period, not next.
        # r0 = stamp+48 here, r5 = TIMER + route offset.
        'late270:','ldrh r2,[r4,#82]','adds r2,#1','strh r2,[r4,#82]',
        'adds r0,#16','cmp r0,#1920','it hi','movhi r0,#1920',
        'str r0,[r5,#0x540]','bx lr',
        'count270:','ldrh r2,[r4,#82]','adds r2,#1','strh r2,[r4,#82]',
        'ok270:','bx lr',
        # Wrapped END: phase 0 keeps the CC0 rescue. An auxiliary phase
        # goes through the same late check as an in-period END instead
        # of publishing a possibly expired compare (W269 slip). The
        # sentinel stamp is never trusted for a rewrite. A wrapped and
        # expired phase counts twice in HW+82 (diagnostic events, not
        # cycles).
        'wrapped:','ldrh r2,[r4,#82]','adds r2,#1','strh r2,[r4,#82]',
        'cbz r3,rescue270_j','cmp r0,#1616','beq ok270','b check270',
        'rescue270_j:',f'b.w #{rescue:#x}',
        'classic:','cmp r3,#0','beq ok270','b check270','.ltorg'])
