"""W290: adaptive guard phase0 cbz truncation fix (schema 0x0265).

Guard in-time phase0 early-out used cbz r3,ok_j stubbing
to ok274. cbz reaches only +126B forward and ok_j sat
behind branch; Keystone silently truncated encoded offset
instead of erroring. Since W271 (guard growth pushed
ok274 out of cbz range) adaptive phase0 in-time events
landed mid-guard: W271-W278 check274 route load,
W280-W288 recovery-counter increment (HW+138 +1, skip
HW+82 +1, CC rewritten capture+64 via keep_cont), W289
adds r2,#1 with stale r2 stored to HW+138. Continuous/
gate classic path used cmp/beq, unaffected. W290 uses
cmp/beq ok274 same block size; rest delegates recipe289.
"""
import recipe289

producer = recipe289.producer
share_tails = recipe289.share_tails
delivery = recipe289.delivery
TX = recipe289.TX
NEXT = recipe289.NEXT
DMA = recipe289.DMA
END = recipe289.END
LENGTH = recipe289.LENGTH
install = recipe289.install


def guard(b, route):
    # recipe289.guard phase0 in-time branch fixed:
    # cbz reaches +126B max, ok274 ~184B away and
    # ok_j stub behind branch; Keystone silently
    # truncated offset into recovery increment
    # since W271. cmp/beq reaches; stub removal
    # keeps block size.
    b.code('abort263', ['bx lr'])
    b.code('deadline256', ['bx lr'])
    return b.code('deadline290', [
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
        'in_time:', 'cmp r3,#0', 'beq ok274',
        'cmp r0,#1616', 'beq count274',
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
