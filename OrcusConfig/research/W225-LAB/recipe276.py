"""W276: worker drain-merge (fifo getXY), counter readout, pool slimming.

1. Drain-merge lives in fifo.patch(drain=True): the motion worker
   get pops the first msgq slot, then merges contiguous same-token
   backlog into one callback (armed only, ssat XY, HW+140 counts
   merged extras). W275 model: bursts 899 -> 0, gaps/age tail
   unchanged, displacement conserved. Guard/install/edge are
   W274's unchanged (deadline274/edge264 keep_center carryover).
2. Counter readout: HW+136/138 were never exposed by any diag
   page, so the W271/W274 field counters could not be read at
   all. Page 4 slots 8/9 (END/service stamp snapshots, display
   only) become HW words 34 (merge136 | vote138<<16) and 35
   (drain140). Zero code growth; driver branches on schema.
3. Equivalent slimming funds the drain block (pool total was
   94B, drain net +96B, address-dependent widening +12B):
   consumer/producer share one pend tail (tail-branch, same
   writes/registers/flags on exit), enqueue token word lsl+orrs,
   merge lift test ands, guard HW+82 increments factored through
   adr/bx r12, delivery drops its redundant cpsid, okget/okctrl
   share a tail in hw167. No behavior change; callers do not
   rely on flags after these calls (checked at each site).
   A 90B reserve in fifo.patch preserves contiguous fragments
   for hw_start/hw167_body against first-fit nibbling.

stall208 threshold and the sensor-progress watchdog are NOT
preset: no field delta yet, pool margin after drain is single
digits, and the progress watchdog needs still-marker calibration
(W275 decision criteria stand).
"""
import recipe266, recipe267, recipe268, recipe274

share_tails = recipe266.share_tails
NEXT = recipe267.NEXT
TX = recipe268.TX
AFTER_READ = []
def install(b,fix_pop=False):
    # W274 vote/streak controller with narrow byte encodings.
    import recipe264
    return recipe264.install(b, clamp=3, clamp_hi=5, carryover=True,
                             keep_center=True, slim=True, fix_pop=fix_pop)


def guard(b, route):
    # recipe274.guard verbatim except the three HW+82 diagnostic
    # increments share one tail (adr r12,cont; b inc82; bx r12),
    # -6B. r12 is dead after the capture poll; r2 is reloaded by
    # every continuation; exit flags match the inline version.
    b.code('abort263', ['bx lr'])
    b.code('deadline256', ['bx lr'])
    rescue = b.code('rescue274', [
        'cmp r0,#512', 'bhi near_end', 'adds r0,#96', 'b set',
        'near_end:', 'cmp r0,#1984', 'blo done', 'movs r0,#96',
        'set:', 'str r0,[r5,#0x540]',
        'done:', 'bx lr'])
    return b.code('deadline276', [
        'cmp r3,#3', 'bhi ok274',
        'ldr r5,=0x5f9a3000', 'ldr r2,[r5,#0x554]', 'movs r0,#1',
        'str r0,[r5,#84]', 'dsb sy',
        'movs r0,#8', 'mov r12,r0',
        'poll:', 'ldr r0,[r5,#0x554]', 'cmp r0,r2', 'bne ready',
        'subs.w r12,r12,#1', 'bne poll',
        'ready:', 'ldrb r2,[r4,#126]', 'cmp r2,#128', 'blo classic',
        'cbnz r6,wrapped', 'ldr r2,[r5,#0x148]', 'cbnz r2,wrapped',
        'cmp r0,#1984', 'blo in_time', 'cbnz r3,wrapped',
        f'b.w #{rescue:#x}',
        'in_time:', 'cbz r3,ok274', 'cmp r0,#1616', 'beq count274',
        'ldrb r2,[r4,#1]', 'cbz r2,check274',
        'movw r2,#1616', 'str r2,[r5,#0x554]',
        'check274:', f'ldr r2,={route:#x}', 'ldrb r2,[r2,r3]',
        'add r5,r2',
        'ldr r6,[r5,#0x540]', 'adds r0,#48', 'cmp r0,r6', 'bls ok274',
        'ldrb r2,[r4,#126]', 'cmp r2,#128', 'blo ordinary',
        'b late274',
        'ordinary:', 'cmp r3,#3', 'beq release', 'cmp r3,#1',
        'mov.w r3,#0',
        'it eq', 'strbeq r3,[r4,#80]', 'bx lr',
        'release:', 'cmp r0,#1856', 'it ls', 'strls r0,[r5,#0x540]',
        'bx lr',
        'late274:', 'subs r2,r0,r6',
        'cmp r2,#36', 'bls keep274',
        'movs r2,#0', 'strb r2,[r4,#40]', 'movs r2,#1', 'strb r2,[r4,#42]',
        'ldrh r2,[r4,#138]', 'adds r2,#1', 'strh r2,[r4,#138]',
        'keep274:', 'adr r12,keep_cont', 'b inc82',
        'keep_cont:', 'movw r2,#1956', 'cmp r0,r2', 'bhs early274',
        'adds r0,#16', 'cmp r0,#1984', 'it hi', 'movhi r0,#1920',
        'str r0,[r5,#0x540]', 'bx lr',
        'early274:', 'movs r0,#96', 'str r0,[r5,#0x540]', 'bx lr',
        'count274:', 'mov r12,lr', 'b inc82',
        'ok274:', 'bx lr',
        'wrapped:', 'adr r12,wrap_cont', 'b inc82',
        'wrap_cont:', 'cbz r3,rescue274_j', 'cmp r0,#1616', 'beq ok274',
        'b check274',
        'rescue274_j:', f'b.w #{rescue:#x}',
        'classic:', 'cmp r3,#0', 'beq ok274', 'b check274',
        'inc82:', 'ldrh r2,[r4,#82]', 'adds r2,#1', 'strh r2,[r4,#82]',
        'bx r12', '.ltorg'])


def _pend(b):
    if 'pend418' not in b.symbols:
        b.code('pend418', [
            'ldr r2,=0xe000e234', 'movs r0,#4', 'str r0,[r2]', 'bx lr', '.ltorg'])
    return b.symbols['pend418']


def consumer(b):
    # recipe266.consumer with the pend tail shared (see docstring).
    pend = _pend(b)
    return b.code('dequeue276', [
        'ldrd r0,r1,[r4,#88]', 'tst r0,#0x800', 'beq valid',
        'bic r0,r0,#0xff000000', 'movs r1,#0',
        'valid:', 'bic r0,r0,#0x800', 'strd r0,r1,[sp]',
        'ldrb r0,[r4,#104]', 'subs r0,#1', 'strb r0,[r4,#104]', 'beq done',
        'ldrd r0,r1,[r4,#128]', 'strd r0,r1,[r4,#88]',
        f'b.w #{pend:#x}',
        'done:', 'bx lr', '.ltorg'])


def producer(b):
    # recipe274.producer with pend tail shared and narrow encodings.
    pend = _pend(b)
    merge = b.code('merge276', [
        'ldrb r0,[r5,#1]', 'ands r0,#8', 'bne done',
        'adds r5,#3', 'adds r1,r4,#131', 'adds r0,r5,#4',
        'merge_loop:', 'ldrsh.w r2,[r5]', 'ldrsh.w r3,[r1]',
        'adds r2,r3', 'ssat r2,#16,r2', 'strh r2,[r1]',
        'adds r5,#2', 'adds r1,#2', 'cmp r5,r0', 'bne merge_loop',
        'adds r1,#1', 'ldrh r2,[r1]', 'adds r2,#1', 'strh r2,[r1]',
        'done:', 'bx lr'])
    return b.code('enqueue276', [
        'cmp r6,#2', f'bhs.w #{merge:#x}', 'ldrd r0,r1,[r5]',
        'cbz r6,first', 'tst r0,#0x800', 'bne done',
        'strd r0,r1,[r4,#128]', 'b pend',
        'first:', 'strd r0,r1,[r4,#88]',
        'uxtb r0,r0', 'lsls r0,#16', 'movw r2,#0x707', 'orrs r0,r2',
        'str r0,[r4,#12]',
        'pend:', 'adds r6,#1', 'strb r6,[r4,#104]',
        f'b.w #{pend:#x}',
        'done:', 'bx lr', '.ltorg'])


def delivery(b):
    # Page 4 slots 8/9: HW word34 (merge136|vote138<<16) and
    # word35 (drain140) replace the END/service stamp snapshots.
    # snapshot_words masks interrupts itself, so the caller's
    # cpsid in recipe264.delivery is redundant here (-4B).
    assert b.image.u32(0xe06ecc8) == 0x2300e02a
    return b.code('delivery264', [
        'push {r7,lr}',
        'ldr r6,=0x23024000', 'adr r2,table', f'bl #{b.symbols["snapshot_words"]:#x}',
        'ldr r2,=0x2300e02e', 'ldrh r0,[r2]', 'strh r0,[r1]',
        'ldrh r0,[r2,#2]', 'strh r0,[r1,#2]',
        '.hword 0xf387,0x8810', 'pop {r7,pc}', '.ltorg', '.align 2', 'table:',
        '.byte 11,0,1,13,27,25,2,10,30,34,35,31'])
