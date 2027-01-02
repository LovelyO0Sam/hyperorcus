"""W289: empty first-sample and probe XY zeroing (schema 0x0264).

W287 zeroed a non-motion spare at depth 1. Two empty-XY
paths remained: a depth 0 empty first sample was stored
verbatim, and the idle probe sets the motion bit on an
empty sample before enqueue, so its XY was stored verbatim
as a motion sample. W289 moves the non-motion XY zeroing
ahead of the depth split (first and spare both, same code
size) and zeroes the sample XY bytes in the idle wrapper
when it probes. After W289 no stored sample carries XY
from an empty frame: motion XY is verbatim, everything
else is zero by construction.

Funding (equivalent, gen>=289 only): config-word shift
tests replace wide byte loads in guard/NEXT/DMA/END, merge
ldrsh narrow encodings, idle base derivation, wrap zero
stores through r2; dispatcher reserve carve in hw167 keeps
run+b2 contiguous. Each reclaim is destination/register
equivalent and covered by differential tests.
"""
import recipe287, recipe288

share_tails = recipe288.share_tails
delivery = recipe288.delivery
TX = recipe288.TX
NEXT = recipe287.NEXT.copy()
assert NEXT[:3] == ['ldrb r0,[r4,#126]', 'cmp r0,#128',
                    'blo ordinary_write']
NEXT[:3] = ['ldr r0,[r4,#124]', 'lsls r0,#8', 'bpl ordinary_write']
# DMA/END/LENGTH: adaptive test via config-word shift.
DMA = ['cmp r3,#2', 'blo regular', 'cmp r3,#3', 'bhi regular',
       'ldr r5,[r4,#124]', 'lsls r5,#8', 'it mi', 'movmi r2,#1',
       'regular:', 'cmp r3,#5', 'beq bank7', 'bhi read7',
       'cbz r3,read7', 'adds r0,#4', 'add r0,r0,r3,lsl #2',
       'b program', 'read7:', 'movs r2,#7', 'b program',
       'bank7:', 'adds r0,#28']
END = ['ldr r5,[r4,#124]', 'lsls r5,#8', 'bpl raise_cs',
       'cmp r3,#2', 'beq held',
       'raise_cs:', 'str r0,[r2,#4]', 'held:']
LENGTH = ['cmp r3,#2', 'blo lengths_ready', 'cmp r3,#3',
          'bhi lengths_ready', 'cmp r5,#0', 'it mi',
          'movmi r2,#1', 'lengths_ready:']
AFTER_READ = []
IDLE_FLAG = recipe287.IDLE_FLAG
should_probe = recipe287.should_probe
barrier_action = recipe287.barrier_action


consumer = recipe288.consumer
install = recipe288.install

def producer(b):
    pend = b.symbols['pend418']
    merge = b.code('merge284', [
        'ldrb r0,[r5,#1]', 'and r0,#0x88', 'cmp r0,#0x80',
        'bne barrier284',
        'adds r5,#3', 'adds r1,r4,#131', 'adds r0,r5,#4',
        'merge_loop:', 'ldrsh r2,[r5]', 'ldrsh r3,[r1]',
        'adds r2,r3', 'ssat r2,#16,r2', 'strh r2,[r1]',
        'adds r5,#2', 'adds r1,#2', 'cmp r5,r0', 'bne merge_loop',
        'adds r1,#1', 'ldrh r2,[r1]', 'adds r2,#1', 'strh r2,[r1]',
        'bx lr',
        'barrier284:', 'ldrb r0,[r4,#145]', 'cmp r0,#255',
        'it ne', 'addne r0,#1', 'strb r0,[r4,#145]', 'bx lr'])
    inner = b.code('enqueue289', [
        'cmp r6,#2', 'blo keep289', f'b #{merge:#x}', 'keep289:',
        'ldrd r0,r1,[r5]',
        # Non-motion (empty/lift): zero XY before either store.
        'lsls r2,r0,#16', 'bmi motion289',
        'and r0,r0,#0xffffff', 'and r1,r1,#0xff000000',
        'motion289:', 'cbz r6,first', 'tst r0,#0x800', 'bne done',
        'strd r0,r1,[r4,#128]', 'b pend',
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
        'addw r0,r4,#144', 'ldrb r0,[r0,#16]', 'tst r0,#16',
        'beq tail282',
        'orr r1,#128', 'strb r1,[r5,#1]',
        'addw r0,r4,#144', 'ldrh r1,[r0,#2]', 'adds r1,#1',
        'strh r1,[r0,#2]',
        # Probe report carries zero displacement by construction.
        'movs r0,#0', 'strb r0,[r5,#3]', 'strh r0,[r5,#4]',
        'strb r0,[r5,#6]',
        'tail282:', f'b #{inner:#x}', '.ltorg'])

def guard(b, route):
    # recipe281.guard with config-word shift tests instead of
    # wide byte loads (adaptive = word bit23, gate = bit15):
    # ready and ordinary mode dispatch, same destinations.
    b.code('abort263', ['bx lr'])
    b.code('deadline256', ['bx lr'])
    return b.code('deadline281', [
        'cmp r3,#3', 'bhi ok274',
        'ldr r5,=0x5f9a3000', 'ldr r2,[r5,#0x554]', 'movs r0,#1',
        'str r0,[r5,#84]', 'dsb sy',
        'movs r0,#8', 'mov r12,r0',
        'poll:', 'ldr r0,[r5,#0x554]', 'cmp r0,r2', 'bne ready',
        'subs.w r12,r12,#1', 'bne poll',
        'ready:', 'ldr r2,[r4,#124]', 'lsls r2,#8', 'bpl classic',
        'cbnz r6,wrapped_j', 'ldr r2,[r5,#0x148]', 'cbnz r2,wrapped_j',
        'cmp r0,#1984', 'blo in_time', 'cbnz r3,wrapped_j',
        'b rescue278',
        'wrapped_j:', 'b wrapped',
        'ok_j:', 'b ok274',
        'in_time:', 'cbz r3,ok_j', 'cmp r0,#1616', 'beq count274',
        'ldrb r2,[r4,#1]', 'cbz r2,check274',
        'movw r2,#1616', 'str r2,[r5,#0x554]',
        'check274:', f'ldr r2,={route:#x}', 'ldrb r2,[r2,r3]',
        'add r5,r2',
        'ldr r6,[r5,#0x540]', 'adds r0,#48', 'cmp r0,r6', 'bls ok274',
        'ldr r2,[r4,#124]', 'lsls r2,#8', 'bmi late274',
        'lsls r2,#8', 'bmi force281', 'b ordinary_old',
        'force281:',
        'cmp r0,#1920', 'bhi extreme281',
        'subs r2,r3,#1', 'b reason281',
        'extreme281:', 'movs r2,#3', 'movs r0,#96',
        'reason281:', 'strb.w r2,[r4,#143]',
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
        'inc82:', 'ldr r2,[r4,#124]', 'lsls r2,#8', 'bmi inc82_do',
        'lsls r2,#8', 'bpl inc82_do', 'bx r12',
        'inc82_do:', 'ldrh r2,[r4,#82]', 'adds r2,#1',
        'strh r2,[r4,#82]', 'bx r12', '.ltorg'])
