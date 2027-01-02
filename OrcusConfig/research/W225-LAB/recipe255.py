"""Three timed bank-7 probes on both SOF and ACK. HW+40..43 hold
previous late, early, middle, late. HW+64..67 are signed score (16),
signed run (8), sector (8). +121 probe index, +122 lost observations.
Only the adaptive path owns these slots. Leave FIFO +108 untouched.
"""
import recipe243

# Each read uses the same address/dummy phases with tSRAD = 160 ticks.
NEXT=[
    'ldrb r0,[r4,#126]','cmp r0,#128','blo ordinary_write',
    'cmp r3,#3','bne inc_phase',
    'ldr r0,=0x2fc0e814','ldrb r0,[r0]','ldrb r2,[r4,#121]',
    'add r5,r4,r2','strb r0,[r5,#41]','cmp r2,#2','bhs last_probe',
    'adds r2,#1','strb r2,[r4,#121]','movs r3,#2',
    'cmp r2,#1','ite eq','movweq r2,#960','ldrne r2,[r4,#112]',
    'ldr r0,=0x5f9a354c','str r2,[r0]','subs r2,#160','str r2,[r0,#4]','b next_done',
    'last_probe:','movs r3,#0','b next_done','ordinary_write:']+recipe243.NEXT


def install(b):
    return b.code('edge255',[
        'ldrb r1,[r4,#81]','cbnz r1,paired',
        'seed:','and r1,r2,#127','b discard',
        'paired:','cbz r0,discard','ldrb r3,[r4,#106]','cbnz r3,discard',
        'cmp r0,#2','bne usable','ldr r0,[r4,#68]','adds r0,#1','str r0,[r4,#68]','b usable',
        'discard:','movs r0,#0','str r0,[r4,#40]','str r0,[r4,#64]',
        'strb r0,[r4,#122]','b center',
        'usable:','ldrb r0,[r4,#40]','ldrb r5,[r4,#41]','ldrb r6,[r4,#43]',
        'strb r6,[r4,#40]','strb r5,[r4,#82]','strb r6,[r4,#83]',
        # Accept exactly one change among the four endpoints. Intermediate
        # third values or a return to the previous byte cannot cast a vote.
        'cbz r0,stale','cbz r6,stale','cmp r0,#255','beq stale',
        'cmp r6,#255','beq stale','cmp r0,r6','beq stale',
        'ldrb r3,[r4,#42]','cmp r5,r0','bne lag',
        'cmp r3,r0','beq near','cmp r3,r6','bne stale','movs r3,#2','b positive',
        'near:','movs r3,#3',
        'positive:','movs r5,#1','ldr r0,[r4,#76]','adds r0,#1','str r0,[r4,#76]','b vote',
        'lag:','cmp r5,r6','bne stale','cmp r3,r6','bne stale',
        'movs r3,#1','rsbs r5,r3,#0','ldr r0,[r4,#116]','adds r0,#1','str r0,[r4,#116]','b vote',
        # No fresh direction. Hold the learned center, then try the user
        # seed before dropping the history completely at sixteen misses.
        'stale:','ldrb r3,[r4,#122]','adds r3,#1','strb r3,[r4,#122]',
        'cmp r3,#16','bhs seed','cmp r3,#6','blo center',
        'subs r2,#128','cmp r1,r2','it hi','subhi r2,#2','b clamp',
        'vote:','movs r0,#0','strb r0,[r4,#122]',
        'ldrb r0,[r4,#127]','ands r6,r0,#7','beq center',
        # A crossing between sectors 1 and 2 straddles early, opposite
        # the intended lock boundary (3/1). Reacquire from the user U.
        'ldrb r0,[r4,#67]','strb r3,[r4,#67]','cbz r0,track',
        # Only boost a far transition after a preceding valid observation.
        'cmp r3,#2','it eq','addeq r6,#6',
        'adds r0,r0,r3','cmp r0,#3','bne track',
        # Asymmetric because only sector 2 adds a large positive drive.
        'subs r1,r2,#128','cmp r3,#1','ite eq','addeq r1,#5','subne r1,#2','movs r0,#0','b run',
        'track:','ldrsh r0,[r4,#64]',
        'run:','ldrsb r2,[r4,#66]','muls r2,r5','it mi','movmi r2,#0',
        'adds r2,#1','cmp r3,#2','beq weight',
        'cmp r2,#1','bne weight','cmp r6,#1','it hi','subhi r6,#1',
        'weight:','cmp r2,#6','blo single','movs r2,#6',
        'add r0,r0,r5,lsl #1','adds r0,r0,r5',
        'single:','muls r2,r5','strb r2,[r4,#66]',
        'ldrb r3,[r4,#127]','ands r3,r3,#248','it eq','moveq r3,#40',
        'adds r0,r0,r5','ite mi','rsbmi r2,r0,#0','movpl r2,r0',
        'cmp r2,r3','blo hold','adds r1,r1,r5','movs r0,#0',
        'hold:','strh r0,[r4,#64]',
        'cmp r1,#80','it lo','movlo r1,#80','cmp r1,#105','it hi','movhi r1,#105',
        'mla r2,r5,r6,r1',
        'clamp:','cmp r2,#80','it lo','movlo r2,#80','cmp r2,#105','it hi','movhi r2,#105','b schedule',
        'center:','mov r2,r1',
        # Shift both halves of the last read by 32 ticks per commanded
        # offset. Bound this prediction independently of the user's gain.
        'schedule:','strb r1,[r4,#81]','ldrb r0,[r4,#80]',
        'movs r3,#0','strb r3,[r4,#121]','cbz r0,nominal',
        'adds r3,r0,r2','sub r3,r3,r1,lsl #1','ssat r3,#4,r3',
        'nominal:','movw r1,#1584','sub r1,r1,r3,lsl #5',
        # Keep the target stationary for the first sixteen motion bursts.
        'ldr r3,[r4,#4]','cmp r3,#16','it lo','movwlo r1,#1440','str r1,[r4,#112]',
        'ldr r1,=0x5f9a3544','movw r3,#272','str r3,[r1]',
        'adds r3,#128','str r3,[r1,#12]','adds r3,#160','str r3,[r1,#8]',
        'movs r3,#2','cmp r0,r2','beq done',
        'strb r2,[r4,#80]','ldr r0,=0x2fc0e809','strb r2,[r0]','movs r3,#1',
        'done:','bx lr','.ltorg'])
