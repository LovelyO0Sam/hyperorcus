"""W236. Offsets 81..83 are strong run, boost, consecutive empties.
40/84/116 accumulate long gaps, qualified isolated misses, nonzero XY."""
INIT=['ldr r1,=0x015a1400','str r1,[r4,#124]']

def controller(b,diag=False):
    return b.code('control236',[
        'ldr r1,=0x2300d398','ldrb r0,[r1]','cbz r0,sample',
        'ldr r0,[r4,#64]','adds r0,#1','str r0,[r4,#64]',
        'sample:','ldrb r2,[r4,#126]','ldr r1,=0x2fc0e814',
        'ldrb r0,[r1,#2]','orr r0,#8','cmp r0,#191','bne.w idle',
        'ldrb r0,[r1,#1]','tst r0,#8','bne.w idle',
        'ldrsh r3,[r4,#76]','tst r0,#128','beq.w empty',
        'ldr r0,[r4,#72]','adds r0,#1','str r0,[r4,#72]',
        # Byte loads only. An axis qualifies when the signed word is outside [-1,1].
        'ldrb r0,[r1,#3]','ldrb r5,[r1,#4]','orr r0,r0,r5,lsl #8',
        'ldrb r5,[r1,#5]','ldrb r6,[r1,#6]','orr r5,r5,r6,lsl #8',
        'orrs r6,r0,r5','beq.w weak',
        'ldr r6,[r4,#116]','adds r6,#1','str r6,[r4,#116]',
        'adds r0,#1','uxth r0,r0','cmp r0,#2','bhi strong',
        'adds r5,#1','uxth r5,r5','cmp r5,#2','bls.w weak',
        'strong:','ldrb r0,[r4,#81]','ldrb r1,[r4,#83]',
        'movs r5,#0','strb r5,[r4,#83]','cbz r1,normal',
        'ldrb r5,[r4,#127]','ands r5,r5,#248','it eq','moveq r5,#40','cmp r0,r5','blo restart','cmp r1,#1','bne restart',
        'ldr r1,[r4,#84]','adds r1,#1','str r1,[r4,#84]',
        'sub r3,#1280','movs r1,#14','strb r1,[r4,#82]',
        'movs r0,#1','b update',
        'restart:','movs r0,#1','strb r0,[r4,#81]','b reset',
        'normal:','cmp r0,#255','it lo','addlo r0,#1',
        'cmp r0,#8','blo update','adds r3,#1',
        'update:','strb r0,[r4,#81]','ssat r3,#16,r3','strh r3,[r4,#76]',
        'ldrb r1,[r4,#127]','and r1,#7','ldrh r0,[r4,#78]','mla r0,r3,r1,r0',
        'ubfx r3,r0,#0,#15','strh r3,[r4,#78]',
        'ldrb r3,[r4,#82]','cbz r3,dither','subs r3,#1','strb r3,[r4,#82]',
        'subs r2,r2,r1','b clamp','dither:','add r2,r2,r0,asr #15','clamp:',
        'cmp r2,#80','it lo','movlo r2,#80','cmp r2,#105','it hi','movhi r2,#105','b choose',
        # Only the first empty may be pending. Hold scheduled U for that beat.
        'weak:','movs r0,#0','strb r0,[r4,#81]','movs r0,#255','strb r0,[r4,#83]','b reset',
        'empty:',
        # W238 counts every empty read in mode 3, including reads after the
        # four-beat active window (used only for telemetry, not for control).
        *(['ldr r5,[r4,#0x98]','adds r5,#1','str r5,[r4,#0x98]'] if diag else []),
        'ldrb r0,[r4,#81]','ldrb r1,[r4,#83]','orrs r5,r0,r1','beq idle',
        'cmp r1,#255','it eq','moveq r1,#0',
        'cmp r1,#4','bhs idle','adds r1,#1','strb r1,[r4,#83]',
        'ldr r0,[r4,#68]','adds r0,#1','str r0,[r4,#68]',
        'cmp r1,#1','beq hold','cmp r1,#2','bne reset',
        'ldr r0,[r4,#40]','adds r0,#1','str r0,[r4,#40]','b reset',
        'hold:','movs r3,#0','bx lr',
        'idle:','movs r0,#0','strb r0,[r4,#81]','strb r0,[r4,#83]',
        'reset:','movs r0,#0','strb r0,[r4,#82]','str r0,[r4,#76]',
        'choose:','movs r3,#0','ldrb r0,[r4,#80]','cmp r0,r2','beq done',
        'strb r2,[r4,#80]','ldr r0,=0x2fc0e809','strb r2,[r0]','movs r3,#1',
        'done:','bx lr','.ltorg'])
