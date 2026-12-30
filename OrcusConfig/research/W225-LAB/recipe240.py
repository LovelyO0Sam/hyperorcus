"""W240: legacy sensor tuning persisted in MRAM extension slot 0x1A72E0.

Actual record layout written by legacy_save (16 bytes, no magic):
  2     legacyFlags
  3     highDpi (0..4)
  4     legacyFlags ^ 0xA5
  5     highDpi ^ 0x5A
  other bytes are not written by this recipe and remain the boot-zeroed RAM
  buffer contents (zero in the normal W240 path).
legacy_load calls NVM_READ, accepts the record only when both complements and
the highDpi range check pass, then copies flags/highDpi into HW+0xA0/0xA1. If
the read fails or the record does not validate, existing RAM values are kept.
NVM_READ/NVM_WRITE are the STOCK 1.10 wrappers 0x0E0735C4/0x0E0735E0 (the
ORCUS 0.0.1.9 source uses 0x0E07359C/0x0E0735B8, which are different code in
this image). They dispatch to the memory-mapped NVM backend; NVM_WRITE requires
16-byte aligned offset, buffer and length.
Stock 1.10 profile storage is [0x1A7000,0x1A72D0) (length 0x2D0, read at
0xE07398A and written at 0xE0736A8/0xE073724). ORCUS's PERSIST record uses
0x1A72D0; W240 uses the next 16-byte line 0x1A72E0. The next known factory
owner is 0x1A8000.
"""
LEG = 0x230240A0
BUF = 0x230240B0
NVM_OFFSET = 0x1A72E0
NVM_READ = 0x0E0735C4
NVM_WRITE = 0x0E0735E0


def install(b):
    tab_dsfix = b.alloc('leg240_tab_dsfix', bytes([0x7f, 0, 0x4e, 3, 0x4f, 31, 0x51, 3, 0x52, 31, 0xff]), 1)
    tab_dsoff = b.alloc('leg240_tab_dsoff', bytes([0x7f, 5, 0x44, 0x45, 0xff]), 1)
    tab_smooth = b.alloc('leg240_tab_smooth', bytes([0x7f, 12, 0x4d, 2, 0x7f, 24, 0x54, 2, 0xff]), 1)
    run_tab = b.code('leg240_run_tab', [
        'push {r6,lr}', 'mov r6,r0',
        'loop:', 'ldrb r0,[r6],#1', 'cmp r0,#0xff', 'beq ok',
        'ldrb r1,[r6],#1', 'blx r5', 'cbz r0,bad', 'b loop',
        'ok:', 'movs r0,#1', 'pop {r6,pc}',
        'bad:', 'movs r0,#0', 'pop {r6,pc}', '.ltorg'])
    load = b.code('legacy_load', [
        'push {r0,r3,r4,r5,r6,lr}',
        f'ldr r5,={LEG:#x}', 'add.w r4,r5,#0x10',
        f'ldr r0,={NVM_OFFSET:#x}', 'mov r1,r4', 'movs r2,#16', f'bl #{NVM_READ:#x}',
        'cmp r0,#0', 'bne out',
        'ldrb r0,[r4,#2]', 'ldrb r1,[r4,#4]', 'eor r2,r0,#0xa5', 'cmp r2,r1', 'bne out',
        'ldrb r0,[r4,#3]', 'cmp r0,#4', 'bhi out',
        'ldrb r1,[r4,#5]', 'eor r2,r0,#0x5a', 'cmp r2,r1', 'bne out',
        'strb r0,[r5,#1]', 'ldrb r0,[r4,#2]', 'strb r0,[r5]',
        'out:', 'pop {r0,r3,r4,r5,r6,pc}', '.ltorg'])
    save = b.code('legacy_save', [
        # NVM_WRITE leaves r3 as an odd MRAM address; cfg_set8 saved PRIMASK
        # in r3 across this call, so preserve it here.
        'push {r3,r4,r5,r6,lr}',
        f'ldr r5,={LEG:#x}', 'add.w r4,r5,#0x10',
        'ldrb r0,[r5]', 'strb r0,[r4,#2]', 'eor r1,r0,#0xa5', 'strb r1,[r4,#4]',
        'ldrb r0,[r5,#1]', 'strb r0,[r4,#3]', 'eor r1,r0,#0x5a', 'strb r1,[r4,#5]',
        f'ldr r0,={NVM_OFFSET:#x}', 'mov r1,r4', 'movs r2,#16', f'bl #{NVM_WRITE:#x}',
        'pop {r3,r4,r5,r6,pc}', '.ltorg'])
    apply_fn = b.code('legacy_apply', [
        'push {r3-r7,lr}', f'bl #{load:#x}',
        f'ldr r4,={LEG:#x}', 'ldrb r7,[r4]', 'ldrb r6,[r4,#1]',
        'orrs r0,r7,r6', 'beq.w ok',
        'ldr r5,=0xe06dae1',
        'movs r0,r7', 'lsrs r0,r0,#2', 'ands r0,r0,#3',
        'cmp r0,#1', 'bne.w ds2',
        f'ldr r0,={tab_dsfix:#x}', f'bl #{run_tab:#x}', 'b smooth',
        'ds2:', 'cmp r0,#2', 'bne smooth',
        f'ldr r0,={tab_dsoff:#x}', f'bl #{run_tab:#x}',
        'smooth:', 'tst r7,#0x20', 'beq dead',
        f'ldr r0,={tab_smooth:#x}', f'bl #{run_tab:#x}',
        'dead:', 'lsrs r0,r7,#6', 'ands r0,r0,#3', 'beq high',
        'movs r4,#0', 'cmp r0,#2', 'it hs', 'movhs r4,#0x3f',
        'movs r0,#0x7f', 'movs r1,#6', 'blx r5',
        'movs r0,#0x6b', 'mov r1,r4', 'blx r5',
        'high:', 'cmp r6,#0', 'beq restore',
        'subs r4,r6,#1', 'it ne', 'addne r4,#127',
        'movs r0,#0x7f', 'movs r1,#13', 'blx r5',
        'movs r0,#0x4f', 'mov r1,r4', 'blx r5',
        'movs r0,#0x7f', 'movs r1,#0', 'blx r5',
        'movs r0,#0x47', 'movs r1,#1', 'blx r5',
        'restore:', 'movs r0,#0x7f', 'movs r1,#7', 'blx r5',
        'ok:', 'movs r0,#1', 'pop {r3-r7,pc}', '.ltorg'])
    return apply_fn, save, load
