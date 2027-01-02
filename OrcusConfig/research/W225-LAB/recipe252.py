"""W252 adaptive mode: two split reads of bank 7 register 07 per poll.
One motion burst only. Markers are frame proxies, not exposure timestamps.
HW+40..43: previous late, early, late, split pair index.
HW+80..83: U, learned center, exported early/late samples.
HW+108 signed vote balance. HW+76/116 early/late totals.
"""
import recipe243, recipe251

# Register address and dummy data reside in the old pulse descriptors.
TX=recipe243.TX+[
    'ldrb r2,[r4,#126]','cmp r2,#128','blo tx_ready',
    'movs r0,#7','str r0,[r1,#12]','movs r0,#0','str r0,[r1,#16]','tx_ready:']
DMA=['cmp r3,#2','blo regular','cmp r3,#3','bhi regular',
     'ldrb r5,[r4,#126]','cmp r5,#128','it hs','movhs r2,#1','regular:']+recipe243.DMA
# Address and data are separate SPIM transfers with CS held throughout.
# Release CS even on a truncated address transaction (bad_length).
END=['ldrb r5,[r4,#126]','cmp r5,#128','blo raise_cs','cmp r3,#2','beq held',
     'raise_cs:','str r0,[r2,#4]','held:']
LENGTH=['cmp r3,#2','blo lengths_ready','cmp r3,#3','bhi lengths_ready',
        'cmp r5,#128','it hs','movhs r2,#1','lengths_ready:']
NEXT=[
    'ldrb r0,[r4,#126]','cmp r0,#128','blo ordinary_write',
    'cmp r3,#5','beq inc_phase','cmp r3,#3','bne inc_phase',
    'ldr r0,=0x2fc0e814','ldrb r0,[r0]','ldrb r2,[r4,#43]',
    'cbnz r2,last_probe','strb r0,[r4,#41]','movs r3,#2','strb r3,[r4,#43]',
    'ldr r0,=0x5f9a354c','movw r2,#1672','str r2,[r0]',
    'movw r2,#1512','str r2,[r0,#4]','b next_done',
    'last_probe:','strb r0,[r4,#42]','movs r3,#0','b next_done',
    'ordinary_write:']+recipe243.NEXT
# Adaptive never emits the classic pause sequence.
AFTER_READ=['ldrb r0,[r4,#126]','cmp r0,#128','bhs continuous',
    *recipe251.AFTER_READ[:4],*recipe251.AFTER_READ[recipe251.AFTER_READ.index('classic:'):]]

def install(b):
    # A changed marker in (early,late] means advance of the frame clock:
    # lengthen the next frame. A change in (previous late,early] means lag.
    # Equal endpoints cover both no change and a return to the old value.
    return b.code('edge252',[
        'mov r3,r1','cmp r0,#2','bne begin','ldr r1,[r4,#68]','adds r1,#1','str r1,[r4,#68]',
        'begin:','and r2,#127','ldrb r1,[r4,#81]','cbnz r1,paired',
        'mov r1,r2','movs r0,#0','str r0,[r4,#108]','str r0,[r4,#40]','b write_center',
        # Ignore lift and invalid motion signatures, but still follow the
        # optical clock on valid stationary/slow samples.
        'paired:','ldrb r5,[r3,#2]','orr r5,#8',
        'cmp r5,#191','bne discard','ldrb r5,[r3,#1]','tst r5,#8','beq usable',
        'discard:','movs r0,#0','str r0,[r4,#40]','str r0,[r4,#108]','b center',
        'usable:','ldrb r0,[r4,#40]','ldrb r5,[r4,#41]','ldrb r6,[r4,#42]',
        'strb r6,[r4,#40]','strb r5,[r4,#82]','strb r6,[r4,#83]',
        'cmp r0,r6','beq center','cbz r0,center','cbz r6,center',
        'cmp r0,#255','beq center','cmp r6,#255','beq center',
        'cmp r5,r0','bne maybe_late','movs r5,#1','ldr r0,[r4,#76]','adds r0,#1','str r0,[r4,#76]','b vote',
        'maybe_late:','cmp r5,r6','bne center','movs r5,#1','rsbs r5,r5,#0',
        'ldr r0,[r4,#116]','adds r0,#1','str r0,[r4,#116]',
        'vote:','ldrb r3,[r4,#127]','ands r6,r3,#7','beq center',
        'ands r3,r3,#248','it eq','moveq r3,#40',
        'ldr r0,[r4,#108]','adds r0,r0,r5','cmp r0,#0','ite mi','rsbmi r2,r0,#0','movpl r2,r0',
        'cmp r2,r3','blo hold','adds r1,r1,r5','movs r0,#0',
        'cmp r1,#80','it lo','movlo r1,#80','cmp r1,#105','it hi','movhi r1,#105',
        'hold:','str r0,[r4,#108]','mul r2,r5,r6','adds r2,r2,r1',
        'cmp r2,#80','it lo','movlo r2,#80','cmp r2,#105','it hi','movhi r2,#105','b write_center',
        'center:','mov r2,r1',
        'write_center:','strb r1,[r4,#81]','movs r0,#0','strb r0,[r4,#43]',
        'ldr r1,=0x5f9a3544','movw r0,#320','str r0,[r1]',
        'movw r0,#672','str r0,[r1,#8]','movw r0,#512','str r0,[r1,#12]',
        'movs r3,#2','ldrb r0,[r4,#80]','cmp r0,r2','beq done',
        'strb r2,[r4,#80]','ldr r0,=0x2fc0e809','strb r2,[r0]','movs r3,#1',
        'done:','bx lr','.ltorg'])
