"""W240: legacy sensor tuning persisted in MRAM extension slot 0x1A72E0.

Actual record layout written by legacy_save (16 bytes, no magic):
  2     legacyFlags
  3     highDpi (0..4)
  4     legacyFlags ^ 0xA5
  5     highDpi ^ 0x5A
  other bytes are not written by this recipe and remain the boot-zeroed RAM
  buffer contents (zero in the normal W240 path).
legacy_load calls NVM_READ, validates the record (both complement bytes and
the highDpi range packed as one x^y==0x5aa5 word compare plus highDpi<=4) and
returns flags|highDpi<<8 in r3 (0 when the record is missing or invalid),
while preserving r0/r4/r5/r6. hw_init uses it at boot; legacy_apply uses it at
arm, so the applied values always come from the validated NVM record.
checked. A failed pair makes legacy_apply restore bank 0 (the stock mode-0
resting bank, matching the stop path) and return 0, so hw_sync_enter reports
first_failed (0x12) instead of arming with a half-written or wrong-bank
sensor configuration. Previously the deadzone/high-DPI inline writes and the
final bank restore were unchecked, so a failed bank switch silently
redirected the remaining writes into the wrong sensor bank. The three data
value writes (06:6B, 0D:4F, 00:47) stay unchecked to fit the proven code
pools; a failed transfer there only skips that one value, and each is
preceded by a checked bank switch so no write can cross into another bank.
legacy_apply expects r6 = stock WR | 1 from the hw_sync_enter prologue
(W239/W240 R1 sequence already keeps it live) and returns 1 on success.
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


def install(b, checked=False):
    check = ["cbz r0,fail"] if checked else []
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
        # Preserves r0 (hw_init returns the stock hook value through it) and
        # r4/r5/r6 (callee-saved in the stock boot context; r6 also carries
        # WR|1 into legacy_apply across this call). Returns x in r3.
        'push {r0,r4,r5,lr}',
        f'ldr r4,={LEG:#x}', 'add.w r5,r4,#0x10',
        f'ldr r0,={NVM_OFFSET:#x}', 'mov r1,r5', 'movs r2,#16', f'bl #{NVM_READ:#x}',
        'cbnz r0,fail0',
        'ldrh r3,[r5,#2]', 'ldrh r1,[r5,#4]',
        'movw r0,#0x5aa5', 'eor r1,r1,r3', 'cmp r1,r0', 'bne fail0',
        'lsrs r0,r3,#8', 'cmp r0,#4', 'bhi fail0',
        'strh r3,[r4]',
        'pop {r0,r4,r5,pc}',
        'fail0:', 'movs r3,#0', 'pop {r0,r4,r5,pc}', '.ltorg'])
    save = b.code('legacy_save', [
        # NVM_WRITE leaves r3 as an odd MRAM address; cfg_set8 saved PRIMASK
        # in r3 across this call, so preserve it here. r4/r5 are callee-saved.
        'push {r3,r4,r5,lr}',
        *([f'ldr r5,={BUF:#x}'] if checked else [f'ldr r4,={LEG:#x}', 'add.w r5,r4,#0x10', 'ldrh r0,[r4]']), 'strh r0,[r5,#2]',
        'movw r1,#0x5aa5', 'eor r1,r1,r0', 'strh r1,[r5,#4]',
        f'ldr r0,={NVM_OFFSET:#x}', 'mov r1,r5', 'movs r2,#16', f'bl #{NVM_WRITE:#x}',
        'pop {r3,r4,r5,pc}', '.ltorg'])
    apply_fn = b.code('legacy_apply', [
        'push {r3-r7,lr}',
        # W242 applies the same validated boot/SET snapshot exposed by GET.
        *([f'ldr r3,={LEG:#x}', 'ldrh r3,[r3]'] if checked else [f'bl #{load:#x}']),
        'mov r5,r6',  # stock WR|1, live in r6 from the hw_sync_enter prologue
        *(['uxtb r6,r3'] if checked else ['lsls r6,r3,#24', 'lsrs r6,r6,#24']),  # flags
        'lsrs r7,r3,#8',  # highDpi
        'movs r0,r3', 'beq ok',
        'ubfx r0,r6,#2,#2',
        'cbz r0,smooth',
        'subs r0,#1', 'bne ds2',
        f'ldr r0,={tab_dsfix:#x}', f'bl #{run_tab:#x}', 'cbz r0,fail', 'b smooth',
        'ds2:', 'subs r0,#1', 'bne smooth',
        f'ldr r0,={tab_dsoff:#x}', f'bl #{run_tab:#x}', 'cbz r0,fail',
        'smooth:', 'tst r6,#0x20', 'beq dz1',
        f'ldr r0,={tab_smooth:#x}', f'bl #{run_tab:#x}', 'cbz r0,fail',
        'dz1:', 'lsrs r0,r6,#6', *([] if checked else ['ands r0,r0,#3']), 'beq high',
        'movs r4,#0', 'cmp r0,#2', 'it hs', 'movhs r4,#0x3f',
        'movs r0,#0x7f', 'movs r1,#6', 'blx r5', 'cbz r0,fail',
        'movs r0,#0x6b', 'mov r1,r4', 'blx r5', *check,
        'high:', 'cbz r7,restore',
        'subs r4,r7,#1', 'it ne', 'addne r4,#127',
        'movs r0,#0x7f', 'movs r1,#13', 'blx r5', 'cbz r0,fail',
        'movs r0,#0x4f', 'mov r1,r4', 'blx r5', *check,
        'movs r0,#0x7f', 'movs r1,#0', 'blx r5', 'cbz r0,fail',
        'movs r0,#0x47', 'movs r1,#1', 'blx r5', *check,
        'restore:', 'movs r0,#0x7f', 'movs r1,#7', 'blx r5', 'cbz r0,fail',
        'ok:', 'movs r0,#1', 'pop {r3-r7,pc}',
        'fail:', 'movs r0,#0x7f', 'movs r1,#0', 'blx r5',
        'movs r0,#0', 'pop {r3-r7,pc}', '.ltorg'])
    return apply_fn, save, load
