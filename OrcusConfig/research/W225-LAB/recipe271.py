"""W271: close the W270 rescue tail, stop vote pollution, keep delta.

W270 rescued a late auxiliary phase by rewriting its compare to
stamp+64 capped at 1920. Three residuals remained, plus the depth-2
queue's silent delta loss:

1. Extreme lateness (stamp >= 1908): the capped rewrite 1920 is
   already expired when hw_advance publishes it (~stamp+12), so the
   auxiliary phase slips to 1920 of the *next* period -- later than
   its nominal compare, after that period's motion read (CC0=32),
   with every following compare expired and rescued in turn. W271
   rewrites that tier to 96 instead (same value as the phase-0 CC0
   rescue): the auxiliary phase fires early next period and the
   nominal compares behind it are still ahead, so the chain
   re-aligns in one beat. The 1857..1907 tier keeps the 1920 cap,
   which still fires in-period with 51..1 ticks of publish margin.
2. Vote pollution: the vote reads marker bytes sampled at the probe
   trigger, so a rescue push (stamp+64 minus nominal compare)
   shifts the sample phase. Under chronic delay every vote carries
   the same offset (push ~79 ticks at 210-tick delay = 2.2 TARGET
   steps of 36) and the integrator walks U to the clamp end, then
   jumps back when the delay clears. When push exceeds one TARGET
   step (36 ticks) the guard now clears HW+40 so that poll takes
   the stale path instead of voting; small rescues keep voting so
   tracking survives mild chronic delay.
3. Asymmetric TARGET clamp: only the late side (TARGET up to 1736)
   squeezes the CC0 publish window; the early side has ~452 ticks
   of slack. The clamp becomes r3 in [-3,+5], TARGET in
   [1448,1736]: late bound unchanged, early tracking range grows
   from 72 to 180 ticks at no chain-length cost.
4. Depth-2 queue merge-on-full: enqueue267 dropped a valid sample
   outright when both slots were occupied, permanently losing its
   delta (the -1.04% report deficit in the field capture). The
   producer now saturating-merges a non-lift sample's XY into the
   spare slot and counts merges at HW+136, so displacement is
   preserved as one larger delta instead of vanishing. Lift
   samples still drop when full (spare is always non-lift; a lift
   delta must not be replayed as on-surface motion). Consumer,
   pacing and slot layout are unchanged; the merge counter lets
   field data separate depth-2 pressure from worker/msgq drain
   bursts (merge count vs INPUTLAB gap count).

Everything else is inherited from W270: non-aborting guard, wrapped
auxiliary rescue, sentinel handling, marker pair in every mode,
parity-gated 07:42 writes, ref208 SOF self-seed, queue retention.
Watchdog stall208 (16 ticks) and the 0x07 marker read are
deliberately untouched: no field evidence yet that either causes
the observed 2.08 ms maximum gap (watchdog counter delta in the
sampling panel decides the former; a burst-pair probe decides the
latter).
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
    return b.code('enqueue271', [
        'cmp r6,#2', 'bhs merge271', 'ldrd r0,r1,[r5]',
        'cbz r6,first', 'tst r0,#0x800', 'bne done',
        'strd r0,r1,[r4,#128]', 'b pend',
        'first:', 'strd r0,r1,[r4,#88]',
        'uxtb r0,r0', 'movw r2,#0x707', 'orr r0,r2,r0,lsl #16',
        'str r0,[r4,#12]',
        'pend:', 'adds r6,#1', 'strb r6,[r4,#104]',
        'ldr r2,=0xe000e234', 'movs r0,#4', 'str r0,[r2]',
        'done:', 'bx lr',
        'merge271:', 'ldrb r0,[r5,#1]', 'tst r0,#8', 'bne done',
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
    rescue = b.code('rescue271', [
        'cmp r0,#512', 'bhi near_end', 'adds r0,#96', 'b set',
        'near_end:', 'cmp r0,#1920', 'blo done', 'movs r0,#96',
        'set:', 'str r0,[r5,#0x540]',
        'done:', 'bx lr'])
    return b.code('deadline271', [
        'cmp r3,#3', 'bhi ok271',
        'ldr r5,=0x5f9a3000', 'ldr r2,[r5,#0x554]', 'movs r0,#1',
        'str r0,[r5,#84]', 'dsb sy',
        'movs r0,#8', 'mov r12,r0',
        'poll:', 'ldr r0,[r5,#0x554]', 'cmp r0,r2', 'bne ready',
        'subs.w r12,r12,#1', 'bne poll',
        'ready:', 'ldrb r2,[r4,#126]', 'cmp r2,#128', 'blo classic',
        'cbnz r6,wrapped', 'ldr r2,[r5,#0x148]', 'cbnz r2,wrapped',
        'cmp r0,#1920', 'blo in_time', 'cbnz r3,wrapped',
        f'b.w #{rescue:#x}',
        'in_time:', 'cbz r3,ok271', 'cmp r0,#1616', 'beq count271',
        'ldrb r2,[r4,#1]', 'cbz r2,check271',
        'movw r2,#1616', 'str r2,[r5,#0x554]',
        'check271:', f'ldr r2,={route:#x}', 'ldrb r2,[r2,r3]',
        'add r5,r2',
        'ldr r2,[r5,#0x540]', 'adds r0,#48', 'cmp r0,r2', 'bls ok271',
        'ldrb r2,[r4,#126]', 'cmp r2,#128', 'blo ordinary',
        'b late271',
        'ordinary:', 'cmp r3,#3', 'beq release', 'cmp r3,#1',
        'mov.w r3,#0',
        'it eq', 'strbeq r3,[r4,#80]', 'bx lr',
        'release:', 'cmp r0,#1856', 'it ls', 'strls r0,[r5,#0x540]',
        'bx lr',
        # Late auxiliary phase. r0 = stamp+48, r2 = nominal compare.
        # push = stamp+64-nominal = r0+16-r2; push > 36 (one TARGET
        # step) invalidates this poll's vote endpoint (HW+40 = 0
        # takes the stale path in edge264).
        'late271:', 'ldr r2,[r5,#0x540]', 'subs r2,r0,r2',
        'cmp r2,#20', 'bls keep271',
        'movs r2,#0', 'strb r2,[r4,#40]',
        'keep271:', 'ldrh r2,[r4,#82]', 'adds r2,#1',
        'strh r2,[r4,#82]',
        # stamp >= 1908 (r0 >= 1956): capped 1920 would already be
        # expired at publish and slip a full period; rewrite to 96
        # so the phase fires early next period, chain re-aligned.
        'movw r2,#1956', 'cmp r0,r2', 'bhi early271',
        'adds r0,#16', 'cmp r0,#1920', 'it hi', 'movhi r0,#1920',
        'str r0,[r5,#0x540]', 'bx lr',
        'early271:', 'movs r0,#96', 'str r0,[r5,#0x540]', 'bx lr',
        'count271:', 'ldrh r2,[r4,#82]', 'adds r2,#1',
        'strh r2,[r4,#82]',
        'ok271:', 'bx lr',
        'wrapped:', 'ldrh r2,[r4,#82]', 'adds r2,#1',
        'strh r2,[r4,#82]',
        'cbz r3,rescue271_j', 'cmp r0,#1616', 'beq ok271',
        'b check271',
        'rescue271_j:', f'b.w #{rescue:#x}',
        'classic:', 'cmp r3,#0', 'beq ok271', 'b check271', '.ltorg'])
