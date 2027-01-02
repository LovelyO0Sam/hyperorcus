"""W246 adaptive window. HW+80 width, +81 strong count, +82 hold
in qualified runs, +83 initial or last qualified width.
Input r0 = weak/invalid (0), strong (1), empty (2); r2 = encoded U.
"""
def install(b, fast=False):
    return b.code('adaptive247' if fast else 'adaptive246',[
        'ldrb r1,[r4,#80]','ldrb r3,[r4,#127]','and r5,r3,#7',
        'cmp r0,#2','bne measured','ldr r6,[r4,#68]','adds r6,#1','str r6,[r4,#68]',
        'measured:','cbz r1,initial','cbz r5,save',
        'add.w r2,r4,#80',
        'cmp r0,#2','beq empty','cbz r0,clear',
        'ldrb r0,[r2,#1]','adds r0,#1','ands r3,r3,#248','it eq','moveq r3,#40',
        'cmp r0,r3','blo count',
        'strb r1,[r2,#3]','ldrb r6,[r2,#2]','cbz r6,shrink',
        'subs r6,#1','strb r6,[r2,#2]','cbnz r6,clear',
        'shrink:','subs r1,r1,r5,lsl #2','cmp r1,#42','it lo','movlo r1,#42',
        # Sliding qualification: an uninterrupted run needs eight fresh
        # samples between probes. Any break resets the full threshold.
        'subs r0,#8','b count',
        # A failed probe goes straight back to the last qualified width.
        # First try a small guard. Another miss without a new qualified
        # run opens the full window. Do not hold maximum across idle.
        'empty:','ldrb r6,[r2,#3]','movs r0,#16',
        'cmp r1,r6','blo rollback','cmp r1,#107','beq idle',
        'cmp r1,r6','bne wide','adds r1,#9','cmp r1,#107','bls hold',
        'wide:','movs r1,#107','b hold',
        # Gain one probes less often after a confirmed failed reduction.
        'rollback:','cmp r5,#1','it eq','moveq r0,#32',
        'b restore',
        # Even maximum width failed: possible idle. W247 preserves the
        # one-group retry even when the saved width is itself maximum.
        'idle:','movs r0,#1','restore:','mov r1,r6',
        'hold:',*(['cmp r0,#1'] if fast else ['cmp r5,#1']),
        'beq store','cmp r1,#107','it eq','moveq r0,#8',
        'store:','strb r0,[r2,#2]','b clear',
        'initial:','lsls r1,r2,#1','subs r1,#255','subs r1,#104','strb r1,[r4,#83]',
        'clear:','movs r0,#0','count:','strb r0,[r4,#81]',
        'save:','strb r1,[r4,#80]','bx lr'])
