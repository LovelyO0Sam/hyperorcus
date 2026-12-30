"""W231 bounded CC3 probe. Uses the former slew rejection counters HW+64..83."""
from pathlib import Path


def build():
    import firmware87
    return firmware87.build(extended=231)


def command(b,ok,fail):
    # SET 0x7f5b, wired only, one atomic pending flag. ISR owns all counters.
    return b.code('probe_request',[
        'ldrb r0,[r4,#2]','cbnz r0,bad','ldr r1,=0x23024000',
        'ldrb r0,[r1]','cmp r0,#3','bne bad',
        'ldrb r0,[r1,#64]','subs r0,#1','cmp r0,#2','bls bad',
        'adds r1,#64','movs r0,#0','str r0,[r1,#4]','str r0,[r1,#8]',
        'str r0,[r1,#12]','str r0,[r1,#16]','movs r0,#1','str r0,[r1]',f'b.w #{ok:#x}',
        'bad:',f'b.w #{fail:#x}','.ltorg'])


def install(b):
    # Called after CC3 END and unpublish. r4=HW, r5=live DMA, r0-r3,r6 scratch.
    # HW+64: state, center(us), index, remaining scan blocks.
    # +68: early zeros, late zeros, hits, last hit center.
    # +72: confirmed hold histogram (68,70,72), hold zeros.
    # +76/80: current early/late sums of absolute X+Y.
    return b.code('probe_step',[
        'add r1,r4,#64','ldrb r0,[r1]','subs r0,#1','cmp r0,#2','bls active','bx lr',
        'active:','ldr r2,[r4,#8]','ldr r3,[r4,#100]','orrs r2,r3',
        'ldrb r3,[r4,#121]','orrs r2,r3','ldrb r3,[r4,#124]','orrs r2,r3','ldr r3,=0x2300e707','ldrb r3,[r3]','orrs r2,r3',
        'ldrb r3,[r5,#2]','orr r3,r3,#8','cmp r3,#191','bne abort',
        'ldrb r3,[r5,#1]','ands r3,r3,#8','orrs r2,r3','bne abort',
        'cmp r0,#0','bne running',
        'ldr r0,=0x40004402','str r0,[r1]','b reset',
        'abort:','movs r0,#5','b finish',
        'running:','ldrb r2,[r1,#2]',
        'and r3,r2,#1',
        'ldrb r0,[r5,#3]','ldrsb r6,[r5,#4]','orr r0,r0,r6,lsl #8',
        'ldrb r6,[r5,#5]','ldrsb r12,[r5,#6]','orr r6,r6,r12,lsl #8',
        'cmp r0,#0','it mi','rsbmi r0,r0,#0','cmp r6,#0','it mi','rsbmi r6,r6,#0',
        'adds r0,r6','cmp r2,#128','bhs hold','cbnz r0,nonzero',
        'adds r3,#4','ldrb r0,[r1,r3]','adds r0,#1','strb r0,[r1,r3]','b next',
        'nonzero:','add r3,r1,r3,lsl #2','ldr r6,[r3,#12]','adds r0,r6','str r0,[r3,#12]',
        'next:','adds r2,#1','strb r2,[r1,#2]','cmp r2,#128','blo schedule',
        'ldrb r3,[r1,#1]',
        'ldrb r0,[r1,#3]','subs r0,#1','strb r0,[r1,#3]','beq done',
        'ldrb r0,[r1,#4]','cmp r0,#48','blo miss',
        'ldrb r0,[r1,#5]','cmp r0,#8','bhi miss',
        'ldr r0,[r1,#16]','cmp r0,#512','blo miss',
        'ldr r6,[r1,#12]','cmp r6,r0,lsr #2','bhi miss',
        'ldrb r0,[r1,#6]','adds r0,#1','strb r0,[r1,#6]','strb r3,[r1,#7]',
        'movs r0,#0','strb r0,[r1,#11]','movs r0,#3','strb r0,[r1]','b late',
        # 127 fixed late samples flip probe parity on the next scan.
        'hold:','cbnz r0,moving','ldrb r0,[r1,#11]','adds r0,#1','strb r0,[r1,#11]',
        'moving:','adds r2,#1','strb r2,[r1,#2]','cmp r2,#255','blo late',
        'ldrb r3,[r1,#1]','ldrb r0,[r1,#11]','cmp r0,#16','bhs miss',
        'lsrs r3,#1','subs r3,#26','ldrb r0,[r1,r3]','adds r0,#1','strb r0,[r1,r3]','b restart',
        'miss:','adds r3,#2','cmp r3,#72','it hi','movhi r3,#68','strb r3,[r1,#1]',
        'restart:','movs r0,#2','strb r0,[r1]','movs r2,#0','strb r2,[r1,#2]',
        'reset:','strh r2,[r1,#4]','str r2,[r1,#12]','str r2,[r1,#16]',
        'schedule:','lsls r2,#31','bmi late','ldrb r0,[r1,#1]','subs r0,#2','b write',
        'late:','ldrb r0,[r1,#1]','adds r0,#2','b write',
        'done:','movs r0,#4','finish:','strb r0,[r1]','movs r0,#70',
        'write:','lsls r0,#4','ldr r2,=0x5f9a354c','str r0,[r2]','bx lr','.ltorg'])


if __name__=='__main__':
    b,im=build()
    b.write(Path(__file__).with_name('W231.hex'))
    print('remaining',sum(z-a for a,z in b.pools))
