"""W287: empty spare XY zeroing (schema 0x0262).

W284 merge barrier drops incoming empty/lift samples at
depth >= 2, but a motion sample could still merge onto an
empty spare stored at depth 1, adding its (assumed zero,
unverified) XY base. W287 zeroes the XY of a non-motion
sample when it is stored as the spare, so the merge base is
zero by construction and the empty-sample XY assumption is
no longer load-bearing for the producer merge. Motion
samples are stored verbatim; lift samples at depth 1 are
still dropped before the store; depth 0 first-sample and
consumer/drain paths are unchanged (an empty first sample
still relies on the stock callback ignoring XY when the
motion bit is clear -- recorded, not assumed away).

Funding (equivalent, gen>=287 only): the enqueue/idle tail
branches to merge/pend/inner use narrow encodings where the
targets are in range (verified by disassembly in the test).
"""
import recipe284

share_tails = recipe284.share_tails
consumer = recipe284.consumer
guard = recipe284.guard
install = recipe284.install
delivery = recipe284.delivery
TX = recipe284.TX
NEXT = recipe284.NEXT
AFTER_READ = []
IDLE_FLAG = recipe284.IDLE_FLAG
should_probe = recipe284.should_probe
barrier_action = recipe284.barrier_action


def producer(b):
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
    inner = b.code('enqueue287', [
        'cmp r6,#2', 'blo keep287', f'b #{merge:#x}', 'keep287:',
        'ldrd r0,r1,[r5]',
        'cbz r6,first', 'tst r0,#0x800', 'bne done',
        # Non-motion spare: zero XY (r0 byte3, r1 bytes0-2)
        # so a later merge adds onto a zero base. Motion bit
        # is sample byte1 bit7 = word bit15.
        'lsls r2,r0,#16', 'bmi store287',
        'and r0,r0,#0xffffff', 'and r1,r1,#0xff000000',
        'store287:', 'strd r0,r1,[r4,#128]', 'b pend',
        'first:', 'strd r0,r1,[r4,#88]',
        'uxtb r0,r0', 'lsls r0,#16', 'movw r2,#0x707',
        'orrs r0,r2', 'str r0,[r4,#12]',
        'pend:', 'adds r6,#1', 'strb r6,[r4,#104]',
        f'b #{pend:#x}',
        'done:', 'bx lr', '.ltorg'])
    return b.code('idle282', [
        'cbnz r6,tail282',
        'ldrb r1,[r5,#1]', 'tst r1,#0x88', 'bne tail282',
        'ldr r0,[r4,#124]', 'lsls r0,#16', 'bmi tail282',
        'ldrb r0,[r4,#160]', 'tst r0,#16', 'beq tail282',
        'orr r1,#128', 'strb r1,[r5,#1]',
        'ldrh.w r0,[r4,#146]', 'adds r0,#1', 'strh.w r0,[r4,#146]',
        'tail282:', f'b #{inner:#x}', '.ltorg'])
