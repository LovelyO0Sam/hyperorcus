"""W273: producer split/loop slimming + vote carryover closure.

1. Vote carryover (W271 residual): clearing HW+40 on a big rescue
   push only invalidated the next poll; the pushed marker byte
   then became the old endpoint (edge264 usable stored HW+43 to
   HW+40 unconditionally), so a single large push could still
   cast one offset vote. The guard now also sets HW+42 (unused
   gap byte between the endpoint bytes 40/41/43); edge264 with
   carryover=True consumes it: that poll takes the stale path
   (stale counter incremented) and HW+40 is zeroed instead of
   inheriting the polluted endpoint. Chronic big push still
   freezes voting and re-seeds via the 12-poll stale path.
2. Producer split for code-pool fragmentation: merge-on-full
   tail becomes its own block (merge273) so head (~64B) and tail
   (~54B) each fit smaller pool fragments; entry branch widens
   to b.w (+2B). XY merge looped over the two axes and the merge
   counter reuses the loop-end pointer: tail 116B total ->
   head+tail measured in RESULTS.
3. Guard otherwise identical to W272 (threshold 1984, lead +48,
   boundary 1908, vote push > 36 invalidation).

Watchdog stall208, 0x07 marker read and worker drain remain
untouched pending field counters (HW+136, watchdog delta,
no-motion rate).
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
    return recipe264.install(b, clamp=3, clamp_hi=5, carryover=True)


def producer(b):
    # IRQ421 only. HW+104 = depth, 88 = oldest, 128 = spare,
    # 136 = merge counter. Merge tail is a separate block so pool
    # fragmentation cannot block the whole producer (W273).
    merge = b.code('merge273', [
        'ldrb r0,[r5,#1]', 'tst r0,#8', 'bne done',
        # XY int16 at sample bytes 3..4/5..6; spare XY at HW+131/133.
        'adds r5,#3', 'addw r1,r4,#131', 'adds r0,r5,#4',
        'merge_loop:', 'ldrsh.w r2,[r5]', 'ldrsh.w r3,[r1]',
        'adds r2,r3', 'ssat r2,#16,r2', 'strh r2,[r1]',
        'adds r5,#2', 'adds r1,#2', 'cmp r5,r0', 'bne merge_loop',
        'adds r1,#1', 'ldrh r2,[r1]', 'adds r2,#1', 'strh r2,[r1]',
        'done:', 'bx lr'])
    return b.code('enqueue273', [
        'cmp r6,#2', f'bhs.w #{merge:#x}', 'ldrd r0,r1,[r5]',
        'cbz r6,first', 'tst r0,#0x800', 'bne done',
        'strd r0,r1,[r4,#128]', 'b pend',
        'first:', 'strd r0,r1,[r4,#88]',
        'uxtb r0,r0', 'movw r2,#0x707', 'orr r0,r2,r0,lsl #16',
        'str r0,[r4,#12]',
        'pend:', 'adds r6,#1', 'strb r6,[r4,#104]',
        'ldr r2,=0xe000e234', 'movs r0,#4', 'str r0,[r2]',
        'done:', 'bx lr', '.ltorg'])


def guard(b, route):
    # Legacy feature-detection names, as in W269/W270.
    b.code('abort263', ['bx lr'])
    b.code('deadline256', ['bx lr'])
    # r1 SPIM, r3 next phase, r4 HW, r6 sticky wrap for auxiliary ENDs.
    # Same skeleton and register contract as the W270 guard; only the
    # late-auxiliary tail changes (vote invalidation + early rewrite).
    rescue = b.code('rescue273', [
        'cmp r0,#512', 'bhi near_end', 'adds r0,#96', 'b set',
        'near_end:', 'cmp r0,#1984', 'blo done', 'movs r0,#96',
        'set:', 'str r0,[r5,#0x540]',
        'done:', 'bx lr'])
    return b.code('deadline273', [
        'cmp r3,#3', 'bhi ok273',
        'ldr r5,=0x5f9a3000', 'ldr r2,[r5,#0x554]', 'movs r0,#1',
        'str r0,[r5,#84]', 'dsb sy',
        'movs r0,#8', 'mov r12,r0',
        'poll:', 'ldr r0,[r5,#0x554]', 'cmp r0,r2', 'bne ready',
        'subs.w r12,r12,#1', 'bne poll',
        'ready:', 'ldrb r2,[r4,#126]', 'cmp r2,#128', 'blo classic',
        'cbnz r6,wrapped', 'ldr r2,[r5,#0x148]', 'cbnz r2,wrapped',
        'cmp r0,#1984', 'blo in_time', 'cbnz r3,wrapped',
        f'b.w #{rescue:#x}',
        'in_time:', 'cbz r3,ok273', 'cmp r0,#1616', 'beq count273',
        'ldrb r2,[r4,#1]', 'cbz r2,check273',
        'movw r2,#1616', 'str r2,[r5,#0x554]',
        'check273:', f'ldr r2,={route:#x}', 'ldrb r2,[r2,r3]',
        'add r5,r2',
        'ldr r6,[r5,#0x540]', 'adds r0,#48', 'cmp r0,r6', 'bls ok273',
        'ldrb r2,[r4,#126]', 'cmp r2,#128', 'blo ordinary',
        'b late273',
        'ordinary:', 'cmp r3,#3', 'beq release', 'cmp r3,#1',
        'mov.w r3,#0',
        'it eq', 'strbeq r3,[r4,#80]', 'bx lr',
        'release:', 'cmp r0,#1856', 'it ls', 'strls r0,[r5,#0x540]',
        'bx lr',
        # Late auxiliary phase. r0 = stamp+48, r2 = nominal compare.
        # push = stamp+64-nominal = r0+16-r2; push > 36 (one TARGET
        # step) invalidates this poll's vote endpoint (HW+40 = 0
        # takes the stale path in edge264).
        'late273:', 'subs r2,r0,r6',
        'cmp r2,#36', 'bls keep273',
        'movs r2,#0', 'strb r2,[r4,#40]', 'movs r2,#1', 'strb r2,[r4,#42]',
        'keep273:', 'ldrh r2,[r4,#82]', 'adds r2,#1',
        'strh r2,[r4,#82]',
        # stamp >= 1908 (r0 >= 1956): capped 1920 would already be
        # expired at publish and slip a full period; rewrite to 96
        # so the phase fires early next period, chain re-aligned.
        'movw r2,#1956', 'cmp r0,r2', 'bhs early273',
        'adds r0,#16', 'cmp r0,#1984', 'it hi', 'movhi r0,#1920',
        'str r0,[r5,#0x540]', 'bx lr',
        'early273:', 'movs r0,#96', 'str r0,[r5,#0x540]', 'bx lr',
        'count273:', 'ldrh r2,[r4,#82]', 'adds r2,#1',
        'strh r2,[r4,#82]',
        'ok273:', 'bx lr',
        'wrapped:', 'ldrh r2,[r4,#82]', 'adds r2,#1',
        'strh r2,[r4,#82]',
        'cbz r3,rescue273_j', 'cmp r0,#1616', 'beq ok273',
        'b check273',
        'rescue273_j:', f'b.w #{rescue:#x}',
        'classic:', 'cmp r3,#0', 'beq ok273', 'b check273', '.ltorg'])
