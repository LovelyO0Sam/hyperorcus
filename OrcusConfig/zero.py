"""ORCUS ZERO. Runs after native recipes and FPS on the sensor worker."""
from superlamzu import advanced as A
from . import sensor


def apply(target):
    wr = A.call(target.WR, target=target)
    rd = A.call(target.RD, target=target)
    # r4 state, r5/r6 mode and variant, r7 requested preset, r8 expected value.
    lines = [
        'push.w {r4-r8,lr}', 'sub sp,#8', 'mov r5,r0', 'mov r6,r1',
        *A.addr('r4', target.SMOOTHING_STATE), 'ldrb r7,[r4]', 'ands r7,r7,#127',
        'beq.w out', 'and r7,r7,#7',
        'cmp r5,#2', 'blo.w pending', 'cmp r5,#7', 'bhi.w pending',
        'cmp r5,#5', 'beq.w pending', 'cmp r6,#1', 'blo.w pending',
        'cmp r6,#3', 'bhi.w pending',
        'mov.w r8,#32', 'sub.w r0,r7,#3', 'cmp r0,#2', 'it ls', 'movls.w r8,#0',
    ]

    def register(page, reg, skip):
        return [
            'movs r0,#127', f'movs r1,#{page}', *wr, 'cmp r0,#0', 'beq.w failed',
            *skip, f'movs r0,#{reg}', 'mov r1,r8', *wr, 'cmp r0,#0', 'beq.w failed',
            f'read{page}:', f'movs r0,#{reg}', 'mov r1,sp', *rd,
            'cmp r0,#0', 'beq.w failed', 'ldrb r0,[sp]', 'cmp r0,r8', 'bne.w failed',
        ]

    lines += ['ldrh.w r0,[r4,#154]','str r0,[sp,#4]','cmp r7,#7','bne defaults',
              'and r8,r0,#63','sub.w r8,r8,#8','defaults:']
    lines += register(6, 107, ['cmp r7,#3', 'blo read6', 'cmp r7,#6', 'beq read6'])
    # Stock values from the 0.0.1.9 dispatcher traces.
    lines += [
        'cmp r7,#7','bne standard','ldr r0,[sp,#4]','lsr.w r8,r0,#8','b custom_smooth','standard:', 'mov.w r8,#2', 'cmp r6,#1', 'beq choose',
        *[ins for mode, value in ((3,16),(4,144),(6,19),(7,39))
          for ins in (f'cmp r5,#{mode}', 'it eq', f'moveq.w r8,#{value}')],
        'choose:', 'str.w r8,[sp,#4]', 'mov r0,r7', 'cmp r0,#6', 'it eq', 'moveq r0,#1', 'cmp r0,#3', 'it hs', 'subhs r0,#3',
        'cmp r0,#1', 'it eq', 'moveq.w r8,#2',
        'cmp r0,#2', 'it eq', 'moveq.w r8,#0','custom_smooth:',
    ]
    for page, reg in ((12,77),(24,84)):
        skip = []
        if page == 24:
            # Existing RC1 reduced records changed only 0C:4D in modes 4/6/7.
            lines += ['cmp r7,#1','it eq','ldreq.w r8,[sp,#4]']
            skip = ['cmp r7,#1', 'beq read24']
        else:
            lines += ['cmp r7,#1','bne normal','cmp r5,#4','bhs normal','ldr.w r8,[sp,#4]','normal:']

        lines += register(page, reg, skip + ['cmp r7,#0', f'beq read{page}', 'cmp r7,#3', f'beq read{page}'])
    # Mode and variant determine the low bits of Downshift B. Only alter
    # bit 6, and only when the register matches the patched recipe.
    lines += [
        'cmp r7,#7','bne restore','movs r0,#127','movs r1,#5',*wr,'cmp r0,#0','beq failed',
        'movs r0,#68','mov r1,sp',*rd,'cmp r0,#0','beq failed',
        'ldrb r1,[sp]','subs r0,r1,#68','cmp r0,#1','bhi failed',
        'ldr r0,[sp,#4]','tst r0,#64','beq restore','subs r1,#64','mov r8,r1',
        'movs r0,#68',*wr,'cmp r0,#0','beq failed','movs r0,#68','mov r1,sp',*rd,
        'cmp r0,#0','beq failed','ldrb r1,[sp]','cmp r1,r8','bne failed','restore:']
    return lines + [
        'movs r0,#127', 'movs r1,#0', *wr, 'cmp r0,#0', 'beq failed',
        'movs r0,#16', 'b publish',
        'failed:', 'movs r0,#127', 'movs r1,#0', *wr,
        'mov r0,r5', 'mov r1,r6', *A.call(sensor.DISPATCH, target=target),
        *A.addr('r1', target.ADV_RAM), 'movs r0,#0', 'strb r0,[r1,#8]', 'strb r0,[r1,#27]',
        'ldrb r0,[r1,#3]', 'cmp r0,#0', 'it ne', 'movne r0,#1', 'strb r0,[r1,#9]',
        'movs r0,#64', 'b publish', 'pending:', 'movs r0,#8',
        'publish:', '.hword 0xf3ef,0x8c10', 'cpsid i',
        'ldrb r1,[r4]', 'and r2,r1,#7', 'cmp r2,r7', 'bne changed',
        'cmp r7,#7','bne unchanged','ldrh.w r2,[r4,#154]','ldr r3,[sp,#4]','cmp r2,r3','bne changed',
        'unchanged:','and r1,r1,#128', 'orrs r0,r7', 'orrs r0,r1', 'strb r0,[r4]',
        'changed:', '.hword 0xf38c,0x8810', 'out:', 'add sp,#8', 'pop.w {r4-r8,pc}',
    ]


def fps(table,target):
    # One SPI transaction for both indexed and explicit tuples. Keep a copy of
    # the requested ID on the stack across native calls and check for races.
    lines=A.without_diagnostic_counters(A._custom_fps_lines(target=target))
    i=lines.index('ldrb r5,[r4,#13]')
    lines[i:i]=[
        'ldrb r0,[r4,#3]','str r0,[sp,#8]','cmp r0,#255','beq custom',
        'cmp r0,#0','bne indexed','strb r0,[r4,#8]','strb r0,[r4,#9]','b.w changed',
        'indexed:','movs r1,#0','strb r1,[r4,#8]','cmp r0,#38','blo table',
        *A.addr('r1',target.TICKS_PER_MS),'ldrb r1,[r1]','subs r2,r1,#1',
        'cmp r2,#7','bhi invalid','tst r1,r2','bne invalid',
        'movs r6,#32','cmp r0,#39','it eq','moveq r6,#16','divide:','lsrs r1,#1','beq ratio','lsrs r6,#1','b divide','ratio:',
        'mov r7,r6','movs r5,#25','b ready',
        'invalid:','movs r0,#1','strb r0,[r4,#9]','b.w changed','table:','subs r0,#1',
        'add r0,r0,r0,lsl #1',*A.addr('r1',table),'add r1,r0',
        'ldrb r5,[r1]','ldrb r6,[r1,#1]','ldrb r7,[r1,#2]','b ready','custom:']
    lines.insert(lines.index('ldrb r7,[r4,#15]')+1,'ready:')
    i=lines.index('movs r0,#255')
    lines[i:i+5]=['ldr r0,[sp,#8]','strb r0,[r4,#8]','ldrb r1,[r4,#3]',
                  'cmp r1,r0','bne changed','cmp r0,#255','bne committed']
    lines.insert(lines.index('changed:')-2,'committed:')
    return lines
