"""W239: apply legacy Advanced Sensor tuning when R1 SensorLock is armed.

Storage at HW+0xA0 (flags) and HW+0xA1 (high-DPI filter id). All-zero means
stock behaviour. The R1 SET 8 carries these two bytes after phase/U/merged.
"""
WR = 0xe06dae0
LEG = 0x230240a0


def install(b):
    tab_dsfix = b.alloc('leg_tab_dsfix', bytes([0x7f, 0, 0x4e, 3, 0x4f, 31, 0x51, 3, 0x52, 31, 0xff]), 1)
    tab_dsoff = b.alloc('leg_tab_dsoff', bytes([0x7f, 5, 0x44, 0x45, 0xff]), 1)
    tab_smooth = b.alloc('leg_tab_smooth', bytes([0x7f, 12, 0x4d, 2, 0x7f, 24, 0x54, 2, 0xff]), 1)
    run_tab = b.code('leg_run_tab', [
        'push {r6,lr}', 'mov r6,r0',
        'loop:', 'ldrb r0,[r6],#1', 'cmp r0,#0xff', 'beq ok',
        'ldrb r1,[r6],#1', 'blx r5', 'cbz r0,bad', 'b loop',
        'ok:', 'movs r0,#1', 'pop {r6,pc}',
        'bad:', 'movs r0,#0', 'pop {r6,pc}', '.ltorg'])
    apply_fn = b.code('legacy_apply', [
        'push {r3-r7,lr}',
        f'ldr r4,={LEG:#x}', 'ldrb r7,[r4]', 'ldrb r6,[r4,#1]',
        'orrs r0,r7,r6', 'beq.w ok',
        f'ldr r5,={WR | 1:#x}',
        # CPI Downshift: bits 2..3 (1 repair, 2 disable).
        'movs r0,r7', 'lsrs r0,r0,#2', 'ands r0,r0,#3',
        'cmp r0,#1', 'bne.w ds2',
        f'ldr r0,={tab_dsfix:#x}', f'bl #{run_tab:#x}', 'cbz r0,fail', 'b smooth',
        'ds2:', 'cmp r0,#2', 'bne smooth',
        f'ldr r0,={tab_dsoff:#x}', f'bl #{run_tab:#x}', 'cbz r0,fail',
        'smooth:', 'tst r7,#0x20', 'beq dead',
        f'ldr r0,={tab_smooth:#x}', f'bl #{run_tab:#x}', 'cbz r0,fail',
        'dead:', 'lsrs r0,r7,#6', 'ands r0,r0,#3', 'beq high',
        'movs r4,#0', 'cmp r0,#2', 'it hs', 'movhs r4,#0x3f',
        'movs r0,#0x7f', 'movs r1,#6', 'blx r5', 'cbz r0,fail',
        'movs r0,#0x6b', 'mov r1,r4', 'blx r5', 'cbz r0,fail',
        'high:', 'cmp r6,#0', 'beq restore', 'cmp r6,#4', 'bhi restore',
        'subs r4,r6,#1', 'it ne', 'addne r4,#127',
        'movs r0,#0x7f', 'movs r1,#13', 'blx r5', 'cbz r0,fail',
        'movs r0,#0x4f', 'mov r1,r4', 'blx r5', 'cbz r0,fail',
        'movs r0,#0x7f', 'movs r1,#0', 'blx r5', 'cbz r0,fail',
        'movs r0,#0x47', 'movs r1,#1', 'blx r5', 'cbz r0,fail',
        'restore:', 'movs r0,#0x7f', 'movs r1,#7', 'blx r5', 'cbz r0,fail',
        'ok:', 'movs r0,#1', 'pop {r3-r7,pc}',
        'fail:', 'movs r0,#0', 'pop {r3-r7,pc}', '.ltorg'])
    return apply_fn
