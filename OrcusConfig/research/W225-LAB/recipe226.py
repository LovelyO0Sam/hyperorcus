"""W226 page 8. Run only at SensorLock entry, never on the report path."""
from pathlib import Path


def protocol(b):
    get = b.code('cfg_get8', [
        'ldr r5,=0x23024000','ldr r0,[r5,#0x7c]','lsrs r0,#8','uxth r0,r0',
        'ldrb r2,[r5]','ldrb r3,[r5,#3]',
        'orr r0,r0,r2,lsl #16','orr r0,r0,r3,lsl #24','str r0,[r4,#16]',
        'ubfx r1,r0,#8,#4','movw r3,#1000','muls r1,r3','add r1,#8000','str r1,[r4,#20]',
        'movw r0,#40000','str r0,[r4,#24]','bx lr','.ltorg'])
    put = b.code('cfg_set8', [
        'ldrb r0,[r4,#14]','ldrb r1,[r4,#15]',
        'lsls r2,r0,#28','bpl valid','lsls r2,r0,#29','bmi bad','valid:',
        'cmp r0,#192','bhs bad','cmp r1,#80','bhs bad',
        'and r2,r1,#15','cmp r2,#13','bhs bad',
        # Require idle and no pending/running auto-arm. STOP clears the retry word.
        'ldr r5,=0x23024000','ldr r2,[r5,#112]','cbnz r2,bad','ldrb r2,[r5]','cbnz r2,bad',
        'adds r5,#125','strb r0,[r5]','strb r1,[r5,#1]',
        'movs r0,#1','bx lr','bad:','movs r0,#0','bx lr','.ltorg'])
    return get, put


def install(b, wr, rd, verify_timing=False, pulse_control=False):
    timing_write = "bl check" if verify_timing else "bl write"
    # Slow and fast dividers are identical in all thirteen presets.
    tab = b.alloc('cfg_fps_table',bytes([20,5,22,4,20,4,36,2,33,2,31,2,29,2,
        27,2,25,2,24,2,22,2,21,2,20,2]),1)
    def bank(n):
        return [f'movs r1,#{n}','bl bank']
    def write(reg, value, verify=False):
        return [f'movs r0,#{reg}',f'movs r1,#{value}','bl check' if verify else 'bl write']
    # r4 flags, r6 packed FPS/filter, r7 FPS pair.
    # All helpers share the outer frame so any failed transfer exits directly.
    return b.code('cfg_sensor_apply',[
        'push {r3-r11,lr}','ldr r0,=0x2302407d','ldrb r4,[r0]','ldrb r6,[r0,#1]',
        # W228 bit 0 only changes the DMA buffer, never the setup sequence.
        *(['orr r0,r4,r6,lsr #3','cmp r0,#1','bls ok'] if pulse_control else
          ['lsrs r0,r6,#4','orrs r0,r4','beq ok']),'movs r7,#0',
        'tst r4,#194','beq ds',*bank(6),'lsls r0,r4,#30','bpl dead',
        'and r0,r6,#15',f'ldr r7,={tab:#x}','add r7,r7,r0,lsl #1',
        'ldrb r1,[r7,#1]','movs r0,#0x53',timing_write,
        'ldrb r1,[r7,#1]','movs r0,#0x62',timing_write,
        'dead:','lsrs r1,r4,#6','beq ds',
        'subs r1,#1','rsbs r1,r1,#0','lsrs r1,#26','movs r0,#0x6b','bl check',
        'ds:','lsls r0,r4,#29','bpl off',*bank(0),
        *write(0x4e,3),*write(0x4f,31),*write(0x51,3),*write(0x52,31),
        'off:','lsls r0,r4,#28','bpl smooth',*bank(5),*write(0x44,0x45),
        'smooth:','lsls r0,r4,#26','bpl ripple',
        *bank(12),*write(0x4d,2,True),*bank(24),*write(0x54,2,True),
        'ripple:','lsrs r6,#4','beq restore',*bank(13),
        'subs r1,r6,#1','it ne','addne r1,#127','movs r0,#0x4f','bl check',
        *bank(0),*write(0x47,1),
        'restore:',*bank(7),'cbz r7,ok','ldrb r1,[r7]','movs r0,#0x42',timing_write,
        'ok:','movs r0,#1','pop {r3-r11,pc}',
        'check:','mov r8,r0','mov r9,r1','mov r10,lr','bl write',
        'mov r0,r8','mov r1,sp',f'bl #{rd:#x}','cbz r0,fail',
        'ldrb r0,[sp]','cmp r0,r9','bne fail','bx r10',
        'bank:','movs r0,#127','write:','mov r11,lr',f'bl #{wr:#x}','cbz r0,fail','bx r11',
        'fail:','movs r0,#0','pop {r3-r11,pc}','.ltorg'])


def build():
    import firmware
    import firmware87
    return firmware87.build(extended=True)


if __name__ == '__main__':
    builder, image = build()
    builder.write(Path(__file__).with_name('W226.hex'))

