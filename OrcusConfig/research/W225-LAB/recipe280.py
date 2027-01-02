"""W280: audit fixes B1/B2/B4/B5/B6 on top of W279 (schema 0x025b).

B1 (severe, W276-W279): the guard's factored HW+82 increment returns
through `adr r12,cont; b inc82; bx r12`. ADR loads the even code
address, so BX to it clears the Thumb bit and takes an INVSTATE
fault on the adaptive late/wrapped paths (reproduced under Unicorn).
W280 adds `adds r12,#1` after both ADR sites. Do not flash
W276-W279 in adaptive mode.

B2: the gate release segment had a 7-tick timing budget (close END
~345 + guard lead 48 vs release compare 400), so ordinary ISR
latency systematically skipped the release and left the sensor
paused forever. W280 moves the close compare 288 -> 256 (budget
39 ticks on both the close and release segments at the default
lead) and, if a gate segment is still late, force-publishes a
release segment at capture+48 instead of skipping it: a late
release unpauses the sensor, a skipped one may never recover.

B4: at U=91 the restart latency L is unmeasured and L >= ~117.8 us
starves the gated frame. The Period config field becomes the gate
lead adjustment in gate-only mode (07:42 U is forced to 91 by
sync_enter): release compare = 1856 - 16*min(Period,92), so
Period 91 keeps the W278 lead (release 400, lead 101.8 us),
Period 80..92 spans lead 90.8..102.8 us. If frames still starve,
the B6 watchdog reopens the gate periodically instead of freezing.

B5: counter semantics are epoch-scoped and exact. arm_b resets
HW+116 (gate beats scheduled / adaptive late votes), HW+76
(releases completed / adaptive early votes), HW+82 (gate beats
lost / adaptive deadline events), HW+138 (gate recoveries /
adaptive vote invalidations) and HW+142..145 state. In gate mode
close = release + skip + pending (HW+142, 0/1) at all times:
wrapped/sentinel guard events no longer count as gate skips, a
forced release counts as a release, and a beat lost to recovery
is counted as a skip at the next gate schedule.

B6: frame-progress watchdog. 64 consecutive non-motion polls in
gate mode (empty, invalid or lifted) schedule a release-only
reopen beat (no close) and increment the recovery counter
HW+138 (page4 word8 high half; pending/skip-streak bytes ride in
page4 word9 high half). Motion resets the stall streak. A still
mouse therefore reopens once per 64 polls, which is harmless; a
paused/starved sensor gets a free-running beat instead of a
permanent freeze.

State bytes: HW+142 pending gate beat, HW+143 consecutive gate
skips (reserved, force-release keeps it zero), HW+144 frame stall
streak, HW+145 reserved. Adaptive and continuous modes keep the
W279 behavior apart from the B1 fix and the arm-time counter
epoch reset.
"""
import recipe243, recipe267, recipe276, recipe277, recipe278, recipe279

share_tails = recipe279.share_tails
consumer = recipe276.consumer
delivery = recipe276.delivery
producer = recipe277.producer
TX = recipe278.TX
AFTER_READ = []

CLOSE, RELEASE, PERIOD, READ = 256, 400, 1997, 32
STALL_LIMIT = 64
assert PERIOD + READ - RELEASE == 1629  # 101.8 us lead at Period 91
# Close publish budget: read END ~169 + guard lead 48 vs CLOSE.
# Release publish budget: close END (CLOSE+57) + 48 vs RELEASE.
assert CLOSE - (169 + 48) == 39
assert RELEASE - (CLOSE + 57 + 48) == 39


def lead_release(period):
    """Release compare for a Period config value (gate-only)."""
    return 1856 - 16 * min(period, 92)


# NEXT is recipe267's with the gate pending/skip-streak bytes
# cleared when a phase3 (release) END is counted at HW+76, so the
# B5 identity close = release + skip + pending holds exactly.
NEXT = recipe267.NEXT.copy()
_i = NEXT.index('str r0,[r4,#76]')
NEXT[_i + 1:_i + 1] = ['movs r0,#0', 'strh.w r0,[r4,#142]']


def install(b):
    # Edge wrapper: adaptive polls tail-branch to the W276 vote
    # controller unchanged; gate-only polls schedule close/release
    # (or a watchdog reopen beat) and return the next phase.
    # Entry: r0 = sample kind (0 invalid/lift, 1 motion, 2 empty),
    # r2 = HW+126, r4 = HW, r6 = HW+64 (control242 slim280 base),
    # so HW+82/116/142/144 use narrow offsets from r6.
    edge = recipe276.install(b)
    return b.code('edge280', [
        'cmp r2,#128', 'blo gate280', f'b.w #{edge:#x}',
        'gate280:',
        # A pending beat at schedule time was lost to recovery:
        # count it as a skip so the identity stays exact.
        'ldrb r3,[r6,#78]', 'cbz r3,fresh280',
        'ldrh r3,[r6,#18]', 'adds r3,#1', 'strh r3,[r6,#18]',
        'fresh280:', 'movs r3,#1', 'strb r3,[r6,#78]',
        'ldr r3,[r4,#116]', 'adds r3,#1', 'str r3,[r4,#116]',
        # Frame-progress watchdog (B6).
        'cmp r0,#1', 'beq motion280',
        'ldrb r3,[r6,#80]', 'adds r3,#1', 'strb r3,[r6,#80]',
        f'cmp r3,#{STALL_LIMIT}', 'blo normal280',
        'movs r3,#0', 'strb r3,[r6,#80]',
        'ldrh.w r3,[r4,#138]', 'adds r3,#1', 'strh.w r3,[r4,#138]',
        'movw r0,#320', 'movs r3,#3', 'b store280',
        'motion280:', 'movs r3,#0', 'strb r3,[r6,#80]',
        'normal280:', 'cmp r2,#92', 'it hi', 'movhi r2,#92',
        'movw r0,#1856', 'sub.w r0,r0,r2,lsl #4', 'movs r3,#2',
        'store280:', 'ldr r1,=0x5f9a354c', 'str r0,[r1]',
        'movw r0,#256', 'str r0,[r1,#4]', 'bx lr', '.ltorg'])


def guard(b, route):
    # recipe278.guard with the B1 Thumb-bit fix, B2 force-release
    # on a late gate segment, and B5 skip counting restricted to
    # lost gate beats (wrapped/sentinel events proceed without
    # counting in gate-only mode; adaptive/continuous unchanged).
    b.code('abort263', ['bx lr'])
    b.code('deadline256', ['bx lr'])
    return b.code('deadline280', [
        'cmp r3,#3', 'bhi ok274',
        'ldr r5,=0x5f9a3000', 'ldr r2,[r5,#0x554]', 'movs r0,#1',
        'str r0,[r5,#84]', 'dsb sy',
        'movs r0,#8', 'mov r12,r0',
        'poll:', 'ldr r0,[r5,#0x554]', 'cmp r0,r2', 'bne ready',
        'subs.w r12,r12,#1', 'bne poll',
        'ready:', 'ldrb r2,[r4,#126]', 'cmp r2,#128', 'blo classic',
        'cbnz r6,wrapped_j', 'ldr r2,[r5,#0x148]', 'cbnz r2,wrapped_j',
        'cmp r0,#1984', 'blo in_time', 'cbnz r3,wrapped_j',
        'b rescue278',
        # cbz/cbnz reach only +126: the wrapped/ok274 labels are
        # farther than that and Keystone silently truncates the
        # offset, so route through these trampolines.
        'wrapped_j:', 'b wrapped',
        'ok_j:', 'b ok274',
        'in_time:', 'cbz r3,ok_j', 'cmp r0,#1616', 'beq count274',
        'ldrb r2,[r4,#1]', 'cbz r2,check274',
        'movw r2,#1616', 'str r2,[r5,#0x554]',
        'check274:', f'ldr r2,={route:#x}', 'ldrb r2,[r2,r3]',
        'add r5,r2',
        'ldr r6,[r5,#0x540]', 'adds r0,#48', 'cmp r0,r6', 'bls ok274',
        'ldrb r2,[r4,#126]', 'cmp r2,#128', 'blo ordinary',
        'b late274',
        'ordinary:', 'ldr r2,[r4,#124]', 'lsls r2,#16',
        'bpl ordinary_old',
        # Late gate segment: force a release at capture+48 (r0),
        # capped into the next cycle, instead of skipping it and
        # leaving the sensor paused (B2). Pending stays set until
        # the release END counts it, so the identity holds.
        'cmp r0,#1920', 'it hi', 'movhi r0,#96',
        'ldr r2,=0x5f9a354c', 'str r0,[r2]',
        'movs r3,#3', 'bx lr',
        'ordinary_old:', 'cmp r3,#3', 'beq release', 'cmp r3,#1',
        'mov.w r3,#0',
        'it eq', 'strbeq r3,[r4,#80]', 'bx lr',
        'release:', 'cmp r0,#1856', 'it ls', 'strls r0,[r5,#0x540]',
        'bx lr',
        'late274:', 'subs r2,r0,r6',
        'cmp r2,#36', 'bls keep274',
        'movs r2,#0', 'strb r2,[r4,#40]', 'movs r2,#1', 'strb r2,[r4,#42]',
        'ldrh r2,[r4,#138]', 'adds r2,#1', 'strh r2,[r4,#138]',
        'keep274:', 'adr r12,keep_cont', 'adds r12,#1', 'b inc82',
        'keep_cont:', 'movw r2,#1956', 'cmp r0,r2', 'bhs early274',
        'adds r0,#16', 'cmp r0,#1984', 'it hi', 'movhi r0,#1920',
        'str r0,[r5,#0x540]', 'bx lr',
        'early274:', 'movs r0,#96', 'str r0,[r5,#0x540]', 'bx lr',
        'count274:', 'mov r12,lr', 'b inc82',
        'ok274:', 'bx lr',
        'wrapped:', 'adr r12,wrap_cont', 'adds r12,#1', 'b inc82',
        'wrap_cont:', 'cbz r3,rescue278', 'cmp r0,#1616', 'beq ok274',
        'b check274',
        'classic:', 'cmp r3,#0', 'beq ok274', 'b check274',
        'rescue278:', 'cmp r0,#512', 'bhi near_end278',
        'adds r0,#96', 'b set278',
        'near_end278:', 'cmp r0,#1984', 'blo ok274', 'movs r0,#96',
        'set278:', 'str r0,[r5,#0x540]', 'bx lr',
        # HW+82 counts adaptive/continuous deadline events only;
        # in gate-only mode wrapped/sentinel events proceed and a
        # lost beat is counted by edge280 at the next schedule.
        'inc82:', 'ldr r2,[r4,#124]', 'lsls r2,#8', 'bmi inc82_do',
        'lsls r2,#8', 'bpl inc82_do', 'bx r12',
        'inc82_do:', 'ldrh r2,[r4,#82]', 'adds r2,#1',
        'strh r2,[r4,#82]', 'bx r12', '.ltorg'])
