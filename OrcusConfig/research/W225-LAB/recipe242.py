"""W242: isolated empty during sustained motion -> bounded U correction.

HW+80 scheduled U, +81 consecutive strong samples, +82 correction TTL,
+83 pending empty. Do not integrate error from the continuous-frame mode.
"""
def controller(b,adaptive=0,edge=False,split_weak=False,gate278=False,slim280=False,slim282=False):
    # W244 shares the RX validation, motion detector and counters.
    def route(kind):
        if not adaptive: return []
        if gate278:
            # W278: route on the gate bit (HW+124 bit15) instead of
            # the adaptive bit, so gate-only polls also reach the
            # edge wrapper (which freezes voting and schedules the
            # shutter writes). Hit/miss counting above is shared.
            return ['ldr r0,[r4,#124]','lsls r0,#16',f'bpl plain{kind}',
                    f'movs r0,#{kind}',f'b.w #{adaptive:#x}',f'plain{kind}:']
        return ['cmp r2,#128',f'blo plain{kind}',f'movs r0,#{kind}',f'b.w #{adaptive:#x}',f'plain{kind}:']
    ops=[
        *([] if edge else ['ldr r1,=0x2300d398','ldrb r0,[r1]','cbz r0,sample',
        'ldr r0,[r4,#64]','adds r0,#1','str r0,[r4,#64]']),
        'sample:','ldrb r2,[r4,#126]',*(['ldrb r3,[r4,#127]'] if slim282 else []),'ldr r1,=0x2fc0e814',
        'ldrb r0,[r1,#2]','orr r0,#8','cmp r0,#191','bne reset',
        'ldrb r0,[r1,#1]','tst r0,#8','bne reset',
        'tst r0,#128','beq empty',
        'ldr r0,[r4,#72]','adds r0,#1','str r0,[r4,#72]',
        # W253 routes every valid motion sample before the strong/weak test.
        # Thus route(0) means invalid or lifted, not a one-count movement.
        *(route(1) if split_weak else []),
        # Byte loads keep the DMA accesses aligned.
        'ldrb r0,[r1,#3]','ldrb r5,[r1,#4]','orr r0,r0,r5,lsl #8',
        'adds r0,#1','uxth r0,r0','cmp r0,#2','bhi strong',
        'ldrb r0,[r1,#5]','ldrb r5,[r1,#6]','orr r0,r0,r5,lsl #8',
        'adds r0,#1','uxth r0,r0','cmp r0,#2','bls reset',
        'strong:',*([] if split_weak else route(1)),'ldrb r0,[r4,#81]','ldrb r1,[r4,#83]','cbz r1,count',
        *(['ands r1,r3,#248'] if slim282 else ['ldrb r1,[r4,#127]','ands r1,r1,#248']),'it eq','moveq r1,#40',
        'cmp r0,r1','ite hs','movhs r1,#14','movlo r1,#0','strb r1,[r4,#82]',
        'movs r0,#0','strb r0,[r4,#83]',
        'count:','cmp r0,#255','it lo','addlo r0,#1','strb r0,[r4,#81]',
        'ldrb r0,[r4,#82]','cbz r0,choose','subs r0,#1','strb r0,[r4,#82]',
        *(['and r1,r3,#7'] if slim282 else ['ldrb r1,[r4,#127]','and r1,#7']),'subs r2,r2,r1',
        'cmp r2,#80','it lo','movlo r2,#80','b choose',
        'empty:',*route(2),'ldrb r0,[r4,#81]','cbz r0,reset',
        'ldr r0,[r4,#68]','adds r0,#1','str r0,[r4,#68]',
        'ldrb r0,[r4,#83]','cbnz r0,reset','movs r0,#1','strb r0,[r4,#83]',
        'movs r3,#0','bx lr',
        'reset:',*route(0),'ldrb r0,[r4,#80]','str r0,[r4,#80]',
        'choose:','movs r3,#0','ldrb r0,[r4,#80]','cmp r0,r2','beq done',
        'strb r2,[r4,#80]','ldr r0,=0x2fc0e809','strb r2,[r0]','movs r3,#1',
        'done:','bx lr','.ltorg']
    if slim280:
        # W280 pool reclaim: r6 = HW+64 base so byte accesses at
        # HW+64..127 use narrow encodings. r6 is dead here (the
        # caller zeroes it in hw_advance; edge controllers reload
        # it before use). Same registers/values/flags otherwise.
        import re
        def narrow(op):
            m = re.fullmatch(r'(ldrb|strb) (r\d+),\[r4,#(\d+)\]', op)
            if m and 64 <= int(m[3]) <= 95:
                return f'{m[1]} {m[2]},[r6,#{int(m[3]) - 64}]'
            return op
        i = ops.index('sample:')
        ops = ops[:i + 1] + ['addw r6,r4,#64'] + [narrow(op) for op in ops[i + 1:]]
    return b.code('control242', ops)
