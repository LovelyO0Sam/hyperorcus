"""W272: guard threshold/lead tightening from advance-latency analysis.

Static path analysis (W272-LAB/RESULTS.md): stamp->publish is ~74
instructions, ~150 CPU cycles at 320 MHz = ~7.5 TIMER ticks (range
5-12), so the model ADVANCE=12 sits at the top of the estimate.
The tightest existing margin is already the 1920 cap tier (13 ticks
at stamp 1907); the changes below keep margins >= 28 ticks and add
no new assumption class:

1. Phase-0 rescue threshold 1920 -> 1984 (guard + rescue block).
   Stamps 1920..1983 now publish the nominal CC0=32 of the next
   period instead of being pushed to 96 (64 ticks of phase shift
   and chain length saved whenever that tier is hit).
   Worst-case margin 40 ticks (period 1991), 28 after ADVANCE.
2. Rescue lead +64 -> +48. r0 is already stamp+48 at the late
   tail, so the rewrite is r0 itself (saves 2B); push becomes
   r0-nominal and the vote-invalidation threshold moves 20 -> 36
   (same push > 36 semantics). Full-rescue chain length
   717+5*delay -> 637+5*delay; chronic-delay ceiling 256 -> 272
   ticks. Lead +32 is deliberately not taken: it would need the
   detection margin cut to 32 and leaves ~20 ticks against an
   unmeasured advance tail.
3. Early-rewrite boundary fix: stamp == 1908 now takes the 96
   rewrite (bhi -> bhs), matching the model and docs; before, the
   capped 1920 was published at the compare tick itself.
4. Equivalent slimming: nominal compare loaded into r6 (dead
   after the wrapped test) instead of reloaded in the late tail
   (-4B); early tail shares the publish store (-4B). Guard
   252B -> 248B measured with the lead change.

Producer (queue merge), install (asymmetric clamp), vote
invalidation semantics and everything else inherited from W271.
Watchdog stall208 and the 0x07 marker read remain untouched
(no field evidence; see W271-LAB).
"""
import recipe266, recipe267, recipe268

share_tails = recipe266.share_tails
consumer = recipe266.consumer
NEXT = recipe267.NEXT
TX = recipe268.TX
AFTER_READ = []


def install(b):
    # W264 vote/streak controller, TARGET offset clamp asymmetric
    # r3 in [-3,+5] (TARGET in [1448,1736]); see module docstring.
    import recipe264
    return recipe264.install(b, clamp=3, clamp_hi=5)


def producer(b):
    # IRQ421 only. HW+104 = depth, 88 = oldest, 128 = spare,
    # 136 = merge counter. RX byte2 = 0xB7 signature (checked before
    # entry), byte1 bit3 = lift, XY int16 at sample bytes 3..4/5..6.
    # Full queue: merge XY into spare with saturation instead of
    # dropping the delta; lift samples still drop.
    return b.code('enqueue272', [
        'cmp r6,#2', 'bhs merge272', 'ldrd r0,r1,[r5]',
        'cbz r6,first', 'tst r0,#0x800', 'bne done',
        'strd r0,r1,[r4,#128]', 'b pend',
        'first:', 'strd r0,r1,[r4,#88]',
        'uxtb r0,r0', 'movw r2,#0x707', 'orr r0,r2,r0,lsl #16',
        'str r0,[r4,#12]',
        'pend:', 'adds r6,#1', 'strb r6,[r4,#104]',
        'ldr r2,=0xe000e234', 'movs r0,#4', 'str r0,[r2]',
        'done:', 'bx lr',
        'merge272:', 'ldrb r0,[r5,#1]', 'tst r0,#8', 'bne done',
        # XY int16 at sample bytes 3..4/5..6; spare XY at HW+131/133.
        'ldrsh.w r2,[r5,#3]',
        'ldrsh.w r3,[r4,#131]', 'adds r2,r3', 'ssat r2,#16,r2',
        'strh r2,[r4,#131]',
        'ldrsh.w r2,[r5,#5]',
        'ldrsh.w r3,[r4,#133]', 'adds r2,r3', 'ssat r2,#16,r2',
        'strh r2,[r4,#133]',
        'ldrh r2,[r4,#136]', 'adds r2,#1', 'strh r2,[r4,#136]',
        'bx lr', '.ltorg'])


def guard(b, route):
    # Legacy feature-detection names, as in W269/W270.
    b.code('abort263', ['bx lr'])
    b.code('deadline256', ['bx lr'])
    # r1 SPIM, r3 next phase, r4 HW, r6 sticky wrap for auxiliary ENDs.
    # Same skeleton and register contract as the W270 guard; only the
    # late-auxiliary tail changes (vote invalidation + early rewrite).
    rescue = b.code('rescue272', [
        'cmp r0,#512', 'bhi near_end', 'adds r0,#96', 'b set',
        'near_end:', 'cmp r0,#1984', 'blo done', 'movs r0,#96',
        'set:', 'str r0,[r5,#0x540]',
        'done:', 'bx lr'])
    return b.code('deadline272', [
        'cmp r3,#3', 'bhi ok272',
        'ldr r5,=0x5f9a3000', 'ldr r2,[r5,#0x554]', 'movs r0,#1',
        'str r0,[r5,#84]', 'dsb sy',
        'movs r0,#8', 'mov r12,r0',
        'poll:', 'ldr r0,[r5,#0x554]', 'cmp r0,r2', 'bne ready',
        'subs.w r12,r12,#1', 'bne poll',
        'ready:', 'ldrb r2,[r4,#126]', 'cmp r2,#128', 'blo classic',
        'cbnz r6,wrapped', 'ldr r2,[r5,#0x148]', 'cbnz r2,wrapped',
        'cmp r0,#1984', 'blo in_time', 'cbnz r3,wrapped',
        f'b.w #{rescue:#x}',
        'in_time:', 'cbz r3,ok272', 'cmp r0,#1616', 'beq count272',
        'ldrb r2,[r4,#1]', 'cbz r2,check272',
        'movw r2,#1616', 'str r2,[r5,#0x554]',
        'check272:', f'ldr r2,={route:#x}', 'ldrb r2,[r2,r3]',
        'add r5,r2',
        'ldr r6,[r5,#0x540]', 'adds r0,#48', 'cmp r0,r6', 'bls ok272',
        'ldrb r2,[r4,#126]', 'cmp r2,#128', 'blo ordinary',
        'b late272',
        'ordinary:', 'cmp r3,#3', 'beq release', 'cmp r3,#1',
        'mov.w r3,#0',
        'it eq', 'strbeq r3,[r4,#80]', 'bx lr',
        'release:', 'cmp r0,#1856', 'it ls', 'strls r0,[r5,#0x540]',
        'bx lr',
        # Late auxiliary phase. r0 = stamp+48, r2 = nominal compare.
        # push = stamp+64-nominal = r0+16-r2; push > 36 (one TARGET
        # step) invalidates this poll's vote endpoint (HW+40 = 0
        # takes the stale path in edge264).
        'late272:', 'subs r2,r0,r6',
        'cmp r2,#36', 'bls keep272',
        'movs r2,#0', 'strb r2,[r4,#40]',
        'keep272:', 'ldrh r2,[r4,#82]', 'adds r2,#1',
        'strh r2,[r4,#82]',
        # stamp >= 1908 (r0 >= 1956): capped 1920 would already be
        # expired at publish and slip a full period; rewrite to 96
        # so the phase fires early next period, chain re-aligned.
        'movw r2,#1956', 'cmp r0,r2', 'bhs early272',
        'adds r0,#16', 'cmp r0,#1984', 'it hi', 'movhi r0,#1920',
        'str r0,[r5,#0x540]', 'bx lr',
        'early272:', 'movs r0,#96', 'str r0,[r5,#0x540]', 'bx lr',
        'count272:', 'ldrh r2,[r4,#82]', 'adds r2,#1',
        'strh r2,[r4,#82]',
        'ok272:', 'bx lr',
        'wrapped:', 'ldrh r2,[r4,#82]', 'adds r2,#1',
        'strh r2,[r4,#82]',
        'cbz r3,rescue272_j', 'cmp r0,#1616', 'beq ok272',
        'b check272',
        'rescue272_j:', f'b.w #{rescue:#x}',
        'classic:', 'cmp r3,#0', 'beq ok272', 'b check272', '.ltorg'])
