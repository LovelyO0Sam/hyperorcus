"""W244 optional release-then-pause. Phase bit 7 enables gate, period
bit 7 selects adaptive. The first read primes the sequence. HW+80..83
are window us, strong run, search complete, consecutive empty count.
"""
import recipe235

TX=recipe235.TX+[
    'movw r0,#0x41c0','ldrb r2,[r4,#126]','lsls r2,#25',
    'it cs','subcs r0,#256','str r0,[r1,#12]',
    'eor r0,#256','str r0,[r1,#16]']

# CC4 releases 13.25 us after timer boundary. CC3 pauses 42..107 us later.
AFTER_READ=[
    'ldrb r0,[r4,#125]','cmp r0,#128','blo continuous',
    'ldrb r0,[r4,#80]','ldrb r2,[r4,#126]','cmp r2,#128','blo classic',
    'movs r2,#212','add r0,r2,r0,lsl #4','b schedule',
    'classic:','subs r0,#48','lsls r0,#4','movw r2,#288',
    'schedule:','ldr r1,=0x5f9a354c','str r0,[r1]','str r2,[r1,#4]',
    'movs r3,#2','continuous:']

def install(b):
    return b.code('adaptive244',[
        'ldrb r1,[r4,#80]','ldrb r3,[r4,#127]','and r5,r3,#7',
        # Count individual on-surface empty samples even with fixed width.
        'cmp r0,#2','bne measured','ldr r6,[r4,#68]','adds r6,#1','str r6,[r4,#68]',
        'measured:','lsls r5,#2','cbz r1,initial','cbz r5,save',
        'cmp r0,#2','beq empty','movs r6,#0','strb r6,[r4,#83]',
        'cbz r0,clear',
        'ldrb r0,[r4,#81]','adds r0,#1','ands r3,r3,#248','it eq','moveq r3,#40',
        'cmp r0,r3','blo count',
        # Gain 1 holds the learned width. Higher gains re-test after
        # eight qualified runs, trading occasional empty probes for drift tracking.
        'ldrb r6,[r4,#82]','cbz r6,shrink','cmp r5,#4','beq clear',
        'subs r6,#1','strb r6,[r4,#82]','cbnz r6,clear',
        'shrink:','subs r1,r1,r5','cmp r1,#42','it lo','movlo r1,#42','b clear',
        'empty:','ldrb r0,[r4,#83]','cmp r0,#4','bhs save',
        'adds r0,#1','strb r0,[r4,#83]','cmp r0,#4','beq reopen',
        'cmp r0,#1','bne wide',
        'adds r1,r1,r5','adds r1,#5','cmp r1,#107','it hi','movhi r1,#107',
        'movs r0,#8','strb r0,[r4,#82]','b clear',
        'reopen:','movs r0,#0','strb r0,[r4,#82]','wide:','movs r1,#107','b clear',
        # Encoded U includes 128, so 2*(U+128)-359 = 2*U-103.
        'initial:','lsls r1,r2,#1','subs r1,#255','subs r1,#104',
        'clear:','movs r0,#0','count:','strb r0,[r4,#81]',
        'save:','strb r1,[r4,#80]','bx lr'])
