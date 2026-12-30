"""W232 wired-only CC1 perturbation. CC3 stays at 70 us."""
from pathlib import Path


def build():
    import firmware87
    return firmware87.build(extended=232)


def install(b, *, paired=False):
    # Same request and guard contract as W231. HW+64: state, periods left,
    # PRBS11, four zero counts, four sums of min(31, abs(dx)+abs(dy)).
    # Transition index = 2 * previous bit + current bit. Idle bit is zero.
    return b.code('probe_step',[
        'add r1,r4,#64','ldrb r0,[r1]','subs r0,#1','cmp r0,#1','bls active','bx lr',
        'active:','ldr r2,[r4,#8]','ldr r3,[r4,#100]','orrs r2,r3',
        'ldrb r3,[r4,#121]','orrs r2,r3','ldrb r3,[r4,#124]','orrs r2,r3',
        'ldr r3,=0x2300e707','ldrb r3,[r3]','orrs r2,r3',
        'ldrb r3,[r5,#2]','orr r3,r3,#8','cmp r3,#191','bne abort',
        'ldrb r3,[r5,#1]','ands r3,r3,#8','orrs r2,r3','bne abort',
        'cmp r0,#0','bne sample',
        *(['ldrb r2,[r1,#1]','lsrs r2,#1','add r2,r2,#1088','ldr r3,=0x5f9a354c','str r2,[r3]',
           'movs r2,#2','strb r2,[r1]','ldrb r2,[r1,#1]','adds r2,#4','strb r2,[r1,#1]',
           'movs r2,#1','strh r2,[r1,#2]'] if paired else ['ldr r2,=0x00010402','str r2,[r1]']),'movs r2,#1','b schedule',
        'abort:','movs r0,#5','b finish',
        'sample:','ldrh r2,[r1,#2]','and r3,r2,#3','add r3,r1,r3,lsl #1',
        'ldrb r0,[r5,#3]','ldrsb r6,[r5,#4]','orr r0,r0,r6,lsl #8',
        'ldrb r6,[r5,#5]','ldrsb r12,[r5,#6]','orr r6,r6,r12,lsl #8',
        'cmp r0,#0','it mi','rsbmi r0,r0,#0','cmp r6,#0','it mi','rsbmi r6,r6,#0',
        'adds r0,r6','cbnz r0,motion',
        'ldrh r6,[r3,#4]','adds r6,#1','strh r6,[r3,#4]','b next',
        'motion:','cmp r0,#31','it hi','movhi r0,#31',
        'ldrh r6,[r3,#12]','adds r6,r0','strh r6,[r3,#12]',
        'next:','eor r0,r2,r2,lsr #2','ubfx r0,r0,#8,#1',
        'orr r2,r0,r2,lsl #1','ubfx r2,r2,#0,#11','strh r2,[r1,#2]',
        'cmp r2,#1','bne schedule','ldrb r0,[r1,#1]','subs r0,#1','strb r0,[r1,#1]',
        *(['tst r0,#63'] if paired else []),'bne schedule','movs r0,#4',
        'finish:','strb r0,[r1]','movs r2,#0',
        *(['ldr r3,=0x5f9a354c','movw r0,#1120','str r0,[r3]'] if paired else []),
        'schedule:','and r2,r2,#1','lsls r2,#6',
        *(['adds r2,#32','ldr r0,=0x5f9a3540','str r2,[r0]','add r2,r2,#384'] if paired else ['add r2,r2,#416']),
        'ldr r0,=0x5f9a3544','str r2,[r0]','bx lr','.ltorg'])


if __name__=='__main__':
    b,im=build()
    b.write(Path(__file__).with_name('W232.hex'))
