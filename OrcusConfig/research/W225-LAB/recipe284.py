"""W284: merge barrier (schema 0x025f), PureSync portable item 4.

Click/wheel events never traverse the motion merge paths: the
sample DMA record carries only motion/lift flags + XY, and
button/wheel reporting is a separate stock path (fifo.py W223
note). A click therefore cannot be swallowed by drain-merge or
the producer merge; the residual risk is ordering against a
merged motion report, which cannot be closed without a known
button-state source (none is documented in this repo).

What the producer merge could swallow is a non-motion sample:
merge276 only rejected lift samples, so an empty sample at
depth >= 2 merged its (possibly stale) XY into the spare.
W284 adds a barrier in the producer merge: merging happens
only for a valid on-surface motion sample
((flags & 0x88) == 0x80). An incoming empty/lift sample at
depth >= 2 is dropped at the barrier and counted in HW+145
(saturating byte, arm-epoch cleared since W283, exposed in
delivery word6 byte1). Depth 0/1 enqueue, consumer, drain
merge (token barrier already), idle probe and gate/adaptive
paths are unchanged. Residual: a motion sample can still
merge onto an empty spare stored at depth 1 (its XY base is
assumed zero; replacing the spare did not fit the code pool).
If empty-sample XY is always zero on hardware (unverified),
behavior is identical to W283 apart from the counter.

Pool funding (equivalent, gen>=284 only): arm epoch strd,
arm_a2 stmia base reuse, watchdog halfword state compare +
narrow foreign tail, stall/ref/ISR/realign base derivations,
dispatcher feed tail merged into b2. Pools 38B/8B.
"""
import recipe282

share_tails = recipe282.share_tails
consumer = recipe282.consumer
guard = recipe282.guard
install = recipe282.install
delivery = recipe282.delivery
TX = recipe282.TX
NEXT = recipe282.NEXT
AFTER_READ = []
IDLE_FLAG = recipe282.IDLE_FLAG
should_probe = recipe282.should_probe


def barrier_action(incoming_flags):
    """merge / drop for a depth>=2 producer sample."""
    return 'merge' if (incoming_flags & 0x88) == 0x80 else 'drop'


def producer(b, gate_check=False):
    # recipe276 producer with the merge barrier inlined in the
    # merge block; idle-probe wrapper identical to recipe282.
    pend = b.symbols['pend418'] if 'pend418' in b.symbols else \
        b.code('pend418', ['ldr r2,=0xe000e234', 'movs r0,#4',
                           'str r0,[r2]', 'bx lr', '.ltorg'])
    merge = b.code('merge284', [
        'ldrb r0,[r5,#1]', 'and r0,#0x88', 'cmp r0,#0x80',
        'bne barrier284',
        'adds r5,#3', 'adds r1,r4,#131', 'adds r0,r5,#4',
        'merge_loop:', 'ldrsh.w r2,[r5]', 'ldrsh.w r3,[r1]',
        'adds r2,r3', 'ssat r2,#16,r2', 'strh r2,[r1]',
        'adds r5,#2', 'adds r1,#2', 'cmp r5,r0', 'bne merge_loop',
        'adds r1,#1', 'ldrh r2,[r1]', 'adds r2,#1', 'strh r2,[r1]',
        'bx lr',
        'barrier284:', 'ldrb r0,[r4,#145]', 'cmp r0,#255',
        'it ne', 'addne r0,#1', 'strb r0,[r4,#145]', 'bx lr'])
    inner = b.code('enqueue284', [
        'cmp r6,#2', 'blo keep284', f'b.w #{merge:#x}', 'keep284:',
        'ldrd r0,r1,[r5]',
        'cbz r6,first', 'tst r0,#0x800', 'bne done',
        'strd r0,r1,[r4,#128]', 'b pend',
        'first:', 'strd r0,r1,[r4,#88]',
        'uxtb r0,r0', 'lsls r0,#16', 'movw r2,#0x707',
        'orrs r0,r2', 'str r0,[r4,#12]',
        'pend:', 'adds r6,#1', 'strb r6,[r4,#104]',
        f'b.w #{pend:#x}',
        'done:', 'bx lr', '.ltorg'])
    return b.code('idle282', [
        'cbnz r6,tail282',
        'ldrb r1,[r5,#1]', 'tst r1,#0x88', 'bne tail282',
        'ldr r0,[r4,#124]',
        # Config word: gate = bit15 (HW+125 bit7), adaptive =
        # bit23 (HW+126 bit7), HW+124 = watchdog counter.
        # gate_check=True is the W285 shift-24 variant, which
        # tests the counter bit7 -- kept only so W285 rebuilds
        # byte-identical; W286 uses the default shift 16.
        'lsls r0,#24' if gate_check else 'lsls r0,#16', 'bmi tail282',
        'ldrb r0,[r4,#160]', 'tst r0,#16', 'beq tail282',
        'orr r1,#128', 'strb r1,[r5,#1]',
        'ldrh.w r0,[r4,#146]', 'adds r0,#1', 'strh.w r0,[r4,#146]',
        'tail282:', f'b.w #{inner:#x}', '.ltorg'])
