"""W269: the deadline guard never aborts the chain; reference self-seeds.

Field telemetry from the W268 run (wired, adaptive + gate, schema 0x0250):

    reads 8242 / wraps 8241 / deadline skips 8243 over ~2 s, current U 0

Every single cycle walked the abort cascade: guard `wrapped` or `failed`
-> slide -> abort263 (phase reset, U byte cleared, skip++) -> phase 4
-> realignment (HW+8 wrap counter ++) -> phase 0. One motion read per
two beats: exactly 4 kHz with doubled deltas. Two chronic triggers:

1. CC5 parked at the 1616 sentinel. The reference never established on
   this machine (refs delta 0, source unknown), so nothing ever latched
   CC5 away from the sentinel; phase >= 1 reads `cmp r0,#1616` and
   aborted every time.
2. An auxiliary END straddling the CC2 wrap. hw_wrap clears
   EVENTS_COMPARE[2] and hands the sticky to the guard; with the chain
   already in the two-beat rhythm the wrap always lands inside an
   auxiliary phase, so the abort path self-sustains.

The Unicorn harness cleared EVENTS_COMPARE[2] and latched CC5 manually,
so every offline suite stayed green while real hardware ran at half
rate. W269 makes the abort unreachable:

- `wrapped` keeps the CC0 rescue but continues the chain;
- `failed` (1616 sentinel) and late captures keep counting HW+82 for
  telemetry but never reset the phase byte or U;
- ref208 accepts the first wired SOF when the cadence anchor is still
  zero (HW+20), so the reference loop can bootstrap (refs > 0, source
  USB SOF) instead of seeding forever.

Everything else is inherited from W268 byte-for-byte: marker pair in
every mode (no 07:40 stop/release), no classic pause scheduling, the
W264 vote map, queue retention, parity-gated 07:42 writes, 8-read CC5
settling, pump/poke, lift filtering and axis restore.
"""
import recipe243, recipe264, recipe266, recipe267, recipe268

share_tails = recipe266.share_tails
consumer = recipe266.consumer
producer = recipe267.producer
NEXT = recipe267.NEXT
TX = recipe268.TX
AFTER_READ = []
install = recipe268.install


def guard(b, route):
    # 8 bounded CC5 capture polls, inherited from W267/W268.
    return _guard(b, route, polls=8)


def _guard(b, route, polls=4):
    # Legacy feature-detection names: every fixture from W253 on probes
    # 'abort263'/'deadline256' presence to pick descriptor origins and CC5
    # priming. W269 keeps the detection surface but the abort semantics
    # themselves are gone (see deadline269 below).
    b.code('abort263', ['bx lr'])
    b.code('deadline256', ['bx lr'])
    # r1 SPIM, r3 next phase, r4 HW, r6 sticky wrap for auxiliary ENDs.
    # Same skeleton as the W266/W267/W268 guard; every abort exit is
    # replaced by a diagnostic count plus a plain continue. The classic
    # (HW+126 < 128) branch keeps the verified W244+ semantics: a late
    # phase-1 write still marks the period for retry.
    rescue=b.code('rescue266',[
        'cmp r0,#512','bhi near_end','adds r0,#96','b set',
        'near_end:','cmp r0,#1920','blo done','movs r0,#96',
        'set:','str r0,[r5,#0x540]',
        'done:','bx lr'])
    return b.code('deadline269',[
        'cmp r3,#3','bhi ok269',
        'ldr r5,=0x5f9a3000','ldr r2,[r5,#0x554]','movs r0,#1','str r0,[r5,#84]','dsb sy',
        # Wait a bounded number of peripheral reads for the cross-domain
        # capture. CC5 is idle between probes, with END unsubscribed.
        f'movs r0,#{polls}','mov r12,r0',
        'poll:','ldr r0,[r5,#0x554]','cmp r0,r2','bne ready',
        'subs.w r12,r12,#1','bne poll',
        'ready:','ldrb r2,[r4,#126]','cmp r2,#128','blo classic',
        'cbnz r6,wrapped','ldr r2,[r5,#0x148]','cbnz r2,wrapped',
        'cmp r0,#1920','blo in_time','cbnz r3,wrapped',f'b.w #{rescue:#x}',
        'in_time:','cbz r3,ok269',
        'cmp r0,#1616','beq count269',
        'ldrb r2,[r4,#1]','cbz r2,check269',
        'movw r2,#1616','str r2,[r5,#0x554]',
        'check269:',f'ldr r2,={route:#x}','ldrb r2,[r2,r3]','add r5,r2',
        'ldr r2,[r5,#0x540]','adds r0,#48','cmp r0,r2','bls ok269',
        'ldrb r2,[r4,#126]','cmp r2,#128','blo ordinary','b count269',
        'ordinary:','cmp r3,#3','beq release','cmp r3,#1','mov.w r3,#0',
        'it eq','strbeq r3,[r4,#80]','bx lr',
        'release:','cmp r0,#1856','it ls','strls r0,[r5,#0x540]','bx lr',
        'count269:','ldrh r2,[r4,#82]','adds r2,#1','strh r2,[r4,#82]',
        'ok269:','bx lr',
        'wrapped:','ldrh r2,[r4,#82]','adds r2,#1','strh r2,[r4,#82]',f'b.w #{rescue:#x}',
        'classic:','cmp r3,#0','beq ok269','b check269','.ltorg'])
