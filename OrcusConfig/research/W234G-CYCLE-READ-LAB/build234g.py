"""W234G: W234F plus op10 multi-cycle gate+read.

Op10 repeats: release 07:40=40, wait for the first target-register change,
perform a 7-byte Motion_Burst either before or after 07:40=41 (flags bit5 and
gap_us delay), and pause. Up to four cycles are stored as '<HBBhh' records.

Original W234F header follows.

W234F: W234E plus op9 paused-read (read before/after 07:40=41 pause).

Op9 releases 07:40=40 once, waits for the first target-register change, then
performs a 7-byte Motion_Burst either before or after writing 07:40=41.  It
returns RX[0..6], first-edge latency, read-end latency and the order bit.

Original W234E header follows.

W234E: W234D plus an op8 closed-loop 07:40 gate-train probe.

Op8 releases 07:40=40 once per interval, waits for the first target-register
change, immediately writes 07:40=41 to pause the frame engine, and scans while
paused for any extra changes.  It records the first-edge latency of up to 16
cycles in HW+0x48..0x67 and the first/last release offsets in frame+16/18.
Default use is 250 us cycles; the polling SPI loop is not an 8 kHz timing path.

Original W234D header follows.

W234D: W234C plus sync-mode hold/pulse diagnostics and W233-order combo.

Copy of the proven W234C probe.  It adds:
- flags bit3 on op1/op2/op3: apply the published PAW3950/3955 sync configuration
  (00:40 |= 0x80, 0D:48=FC, 06:6D=8F, 06:6E=70; op1/op2 also 06:53=06:62=03,
  07:42=19, 07:40=40).
- flags bit4 on op3 (requires bit3): after the sync table, overwrite 06:53/06:62
  with arg1 and 07:42 with arg0, reproducing W233's original final registers
  (sync table first, legacy cfg_apply second).
All ops still force the stock recipe replay on exit.

Original W234b header follows.

W234 / W234b firmware-only frame-register & phase-detector timing lab.

Standalone ORCUS H20 1.10 CPURAD diagnostic firmware (schema 0x022F, W234b).
- Leaves stock IRQ421, IRQ418, TIMER130/131, DPPIC, USB, RF, motion decoder,
  and system clock 100% untouched (no SensorLock hot-path modifications).
- Uses only proven packed FLASH_RECIPES pools (192/192 stock recipe identical).
- SPI claim/restore copies the hardware-tested W193+ sequences verbatim
  (TASKS_STOP, clear events, ENABLE=0, 0x610=FFFFFFFF, ENABLE=7), so an
  in-flight stock burst is aborted and the SPIM is always left enabled.
- Wired-only GROUP1 commands (op 0x7a, target 0, length 8):
    GET 0x7f54 (page 4): 12 result words from HW+0x38..0x67
    GET 0x7f58 (page 8): w0=status | (op<<8) | (mode<<16), w1=0, w2=0x022f
    SET 0x7f5f (reinit): force Bank 0 (retried) + stock 0x0e07f348 sensor replay
    SET 0x7f5b (probe):
      r4[14] (q[15]): op  (0=scan, 1=hold 07:40=0x41, 2=edge-sync pulse 07:40,
                           3=write 07:42 (+opt 06:53/62) & scan, 4=sweep regs,
                           5=burst pair 3B->gap->7B, 6=burst scan 3B motion bit7,
                           7=motion 0->1 edge -> delay arg0 -> wr 07:42=arg1 -> scan 0x17)
      r4[15] (q[16]): bank (0..31; nonzero requires flags bit0)
      r4[16] (q[17]): reg  (0x00..0x7E; 0x7F rejected; op5/6/7 default 0x16/0x17)
      r4[17] (q[18]): samples (0->128; max 255)
      r4[18] (q[19]): gap_us (0..255 extra us delay per sample / between pair reads)
      r4[19] (q[20]): flags (bit0=allow_bank, bit1=raw_mode, bit2=replay_after)
                      ops 1/2/3/7 always replay the stock recipe on exit.
      r4[20..21]:     arg0 u16le (op=1: hold us<=2000; op=2: phase us<=2000;
                                 op=3: U 16..120; op=4: count 1..32;
                                 op=7: write delay after motion edge us<=2000)
      r4[22..23]:     arg1 u16le (op=2: width_us<=500; op=3: slow=fast 0..5;
                                 op=7: U 16..120)

Result layout (HW+0x38..0x67, returned on GET page 4):
  w0: status | (changes<<8) | (done<<16) | (st17_pre<<24)
      status: 0=idle 1=ok 4=spi_timeout 5=bank_restore_fail(no replay) 6=replay_fail
              7=no_edge_timeout 8=busy 9=bad_dma_ptr 10=sensor_not_ready
  w1: first | (last<<8) | (min<<16) | (max<<24)
  w2: (total_us & 0xffff) | (st17_post<<16) | (op<<24)
  w3: (t_pulse_us & 0xffff) | ((t_release_us & 0xffff)<<16)
  w4..w11 (32 bytes at HW+0x48..0x67):
    op 0..3, 7 (normal): 16x u16le transition timestamps (us from t_start)
    op 0..3, 7 (flags&2): first 32 raw byte values
    op 4 (sweep): up to 16x (reg, changes) pairs (2 bytes each, u16le)
    op 5 (burst pair):
      HW+0x48..0x4A: 3-byte partial burst RX[0..2]
      HW+0x4B:       0 (padding)
      HW+0x4C..0x52: 7-byte full burst RX[0..6]
      HW+0x53:       0 (padding)
      t_pulse_us:    first END timestamp (us from t_start)
      t_release_us:  second END timestamp (us from t_start)
      w1:            p3[2] | (p7[2]<<8) | (p3[1]<<16) | (p7[1]<<24)
    op 6 (burst scan):
      normal: 16x u16le 0->1 motion bit7 edge timestamps (us from t_start)
      flags&2: first 16x (RX[1], RX[2]) pairs

Time origin (t_start) per op, so timestamps and t_release share one base:
  op 0 / op 3 / op 4 / op 5 / op 6: first sample / command start after setup.
  op 1: the 07:40=0x41 write landing; t_release is the true hold length.
  op 2: the register edge that armed the pulse; t_pulse/t_release are relative to it.
  op 7: the motion 0->1 edge that armed the delayed 07:42 write; t_pulse = write landing,
        t_release = write completion.
"""
import sys

from pathlib import Path

LAB = Path(__file__).resolve().parent
W225 = LAB.parent / 'W225-LAB'
sys.path.insert(0, str(W225))
sys.path.insert(0, str(LAB.parent / 'W63-V3-DPLL-LAB'))
sys.path.insert(0, str(LAB.parent / 'W74-LONG-LEASE-LAB'))
sys.path.insert(0, str(LAB.parent / 'W88-R38-LEASE-LAB'))

from pair import S, M, patched_image, assemble
from superlamzu.patch import check_external_recipe_entries, recipe_events
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
import target214
from recipes210 import pack

SCHEMA = 0x022F
HW = 0x23024000
PACKET = 0x2300D340
SPIM = 0x5F9A5000
TXBUF = 0x2FC0E800
RXBUF = 0x2FC0E814
GPIO = 0x5F938000
GRTC = 0x5F99C770
TIMER130 = 0x5F9A2000
DF78 = 0x2300DF78
E1EC = 0x2300E1EC
F37D = 0x2300F37D
ICPR5 = 0xE000E2B4
REPLAY = 0x0E07F348


def _pack_recipes(b):
    check_external_recipe_entries(b.image, target=S.RECIPES)
    for index, entry in enumerate(S.RECIPES.FLASH_RECIPES[:5] + S.RECIPES.FLASH_RECIPES[6:7]):
        pairs = recipe_events(b.image, entry, target=S.RECIPES, runner=S.run)
        assert pairs[262:] == bytes.fromhex('c000fe017f0740407f00' if index == 5 else 'c000fe007f0740407f00')
        assert all(x < 128 for x in pairs[:262:2])
        start = entry + 2
        tail = start + 66 * 8
        pack(b, start, tail, pairs[:132], 'headB' if index in (2, 5) else 'headA', str(index))
    entry = S.RECIPES.FLASH_RECIPES[5]
    assert entry == 0xE0874F2
    pairs = recipe_events(b.image, entry, target=S.RECIPES, runner=S.run)
    pack(b, 0xE087518, 0xE087720, pairs[4:134], 'headB', 'rmw')
    for entry in S.RECIPES.FLASH_RECIPES[:3]:
        pairs = recipe_events(b.image, entry, target=S.RECIPES, runner=S.run)
        pack(b, entry + 2 + 66 * 8, entry + 2 + 130 * 8 + 2, pairs[132:260],
             'tailB' if entry in (0xE0867EA, 0xE08794E) else 'tailA', hex(entry))
    for entry in S.RECIPES.FLASH_RECIPES[3:5] + S.RECIPES.FLASH_RECIPES[6:7]:
        pairs = recipe_events(b.image, entry, target=S.RECIPES, runner=S.run)
        pack(b, entry + 2 + 66 * 8, entry + 1044, pairs[132:260],
             'tailB' if entry in (0xE0867EA, 0xE08794E) else 'tailA', hex(entry))
    # Also pack the tail of recipe 5 (64 constant writes after RMW).
    pairs = recipe_events(b.image, S.RECIPES.FLASH_RECIPES[5], target=S.RECIPES, runner=S.run)
    start = 0xE087720
    tail = start + 64 * 8
    d = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    rows = list(d.disasm(b.image.get(start, tail - start), start))
    if rows and rows[-1].address + rows[-1].size == tail and sum(i.mnemonic == 'bl' for i in rows) == 64:
        pack(b, start, tail, pairs[134:262], 'tailB', 'rmw_tail')


def _build_helpers(b):
    # delay_us(r0): clock-speed-independent wait via 1 MHz GRTC SYSCOUNTER.
    delay = b.code('p234_delay', [
        'cmp r0,#0', 'it eq', 'bxeq lr',
        f'ldr r2,={GRTC:#x}', 'ldr r3,[r2]',
        'dly_lp:', 'ldr r12,[r2]', 'subs r12,r12,r3', 'cmp r12,r0', 'blo dly_lp',
        'bx lr', '.ltorg',
    ])
    # spim_reset(): the W193+ takeover/restore sequence, requires r5=SPIM. Clobbers r0.
    # Stops any in-flight stock burst, then leaves the SPIM enabled and idle.
    reset = b.code('p234_reset', [
        'movs r0,#1', 'str.w r0,[r5,#4]',
        'movs r0,#0',
        'str.w r0,[r5,#0x100]', 'str.w r0,[r5,#0x104]', 'str.w r0,[r5,#0x108]',
        'str.w r0,[r5,#0x500]', 'dsb sy',
        'mvn r0,#0', 'str.w r0,[r5,#0x610]',
        'movs r0,#7', 'str.w r0,[r5,#0x500]', 'dsb sy',
        'movs r0,#0',
        'str.w r0,[r5,#0x100]', 'str.w r0,[r5,#0x104]', 'str.w r0,[r5,#0x108]',
        'bx lr', '.ltorg',
    ])
    # xfer_n(r0=len): polled SPIM130 transfer. Expects r5=SPIM, r7=TXBUF.
    # Returns r0=1 on END, r0=0 on bounded timeout (then stops and re-enables SPIM).
    xfer = b.code('p234_xfer', [
        'str.w r0,[r5,#0x740]', 'str.w r0,[r5,#0x708]',
        'movs r0,#0', 'str.w r0,[r5,#0x108]', 'str.w r0,[r5,#0x104]', 'str.w r0,[r5,#0x100]',
        'dsb sy', 'movs r0,#1', 'str.w r0,[r5]',
        'movw r2,#16384',
        'x_wait:', 'ldr.w r0,[r5,#0x108]', 'cmp r0,#0', 'bne x_ok',
        'subs r2,#1', 'bne x_wait',
        # reset() returns through LR; keep xfer's own return address alive.
        'mov r12, lr', f'bl #{reset:#x}', 'mov lr, r12',
        'movs r0,#0', 'bx lr',
        'x_ok:', 'movs r0,#1', 'bx lr',
    ])
    # wr_reg(r0=reg, r1=val) -> r0=1 ok / 0 timeout
    wr = b.code('p234_wr', [
        'push {r4,lr}',
        'orr r0,r0,#0x80', 'strb r0,[r7]', 'strb r1,[r7,#1]',
        f'ldr r2,={GPIO:#x}', 'movs r3,#0x80', 'str r3,[r2,#8]',
        'movs r0,#2', f'bl #{xfer:#x}', 'mov r4,r0',
        f'ldr r2,={GPIO:#x}', 'movs r3,#0x80', 'str r3,[r2,#4]',
        'movs r0,#6', f'bl #{delay:#x}',
        'mov r0,r4', 'pop {r4,pc}', '.ltorg',
    ])
    # rd_reg(r0=reg) -> r0=val, r1=0 ok / 1 timeout
    rd = b.code('p234_rd', [
        'push {lr}',
        'and r0,r0,#0x7f', 'strb r0,[r7]',
        f'ldr r2,={GPIO:#x}', 'movs r3,#0x80', 'str r3,[r2,#8]',
        'movs r0,#1', f'bl #{xfer:#x}', 'cmp r0,#0', 'beq rd_fail',
        'movs r0,#4', f'bl #{delay:#x}',
        'movs r0,#0', 'strb r0,[r7]',
        'movs r0,#1', f'bl #{xfer:#x}', 'cmp r0,#0', 'beq rd_fail',
        f'ldr r2,={GPIO:#x}', 'movs r3,#0x80', 'str r3,[r2,#4]',
        'movs r0,#2', f'bl #{delay:#x}',
        'ldrb r0,[r7,#20]', 'movs r1,#0', 'pop {pc}',
        'rd_fail:',
        f'ldr r2,={GPIO:#x}', 'movs r3,#0x80', 'str r3,[r2,#4]',
        'movs r0,#0', 'movs r1,#1', 'pop {pc}', '.ltorg',
    ])
    # burst(r0=addr, r1=total_len 2..16) -> r0=1 ok / 0 timeout; RX bytes at TXBUF+20 (RXBUF).
    # Note: stock motion burst uses 0x16 + 0x00*(len-1) in a single CS-low EasyDMA xfer,
    # capturing GRTC right after EVENTS_END (before CS high + 2 us inter-burst delay).
    burst = b.code('p234_burst', [
        'push {r4,r5,lr}',
        'mov r4,r1',
        'and r0,r0,#0x7f', 'strb r0,[r7]',
        'movs r2,#1', 'movs r3,#0',
        'b_z:', 'cmp r2,r4', 'bhs b_zdone', 'strb r3,[r7,r2]', 'adds r2,#1', 'b b_z',
        'b_zdone:',
        f'ldr r2,={GPIO:#x}', 'movs r3,#0x80', 'str r3,[r2,#8]',
        'mov r0,r4', f'bl #{xfer:#x}', 'mov r5,r0',
        f'ldr r2,={GRTC:#x}', 'ldr r1,[r2]',
        f'ldr r2,={GPIO:#x}', 'movs r3,#0x80', 'str r3,[r2,#4]',
        'mov r4,r1',
        'movs r0,#2', f'bl #{delay:#x}',
        'mov r0,r5', 'mov r1,r4', 'pop {r4,r5,pc}', '.ltorg',
    ])
    # bank0(): force Bank 0 before any stock replay (the stock recipe assumes it).
    # Retried like the validated sensor_reinit; r0=1 ok / 0 gave up. wr/delay
    # clobber r2/r3, so the retry count lives in callee-saved r4.
    bank0 = b.code('p234_bank0', [
        'push {r4,lr}', 'movs r4,#8',
        'b0_lp:', 'movs r0,#0x7f', 'movs r1,#0', f'bl #{wr:#x}', 'cmp r0,#0', 'bne b0_ok',
        'movs r0,#50', f'bl #{delay:#x}', 'subs r4,#1', 'bne b0_lp',
        'movs r0,#0', 'pop {r4,pc}',
        'b0_ok:', 'movs r0,#1', 'pop {r4,pc}', '.ltorg',
    ])
    return delay, xfer, wr, rd, burst, reset, bank0


def _build_claim_and_cleanup(b, delay, wr, rd, reset):
    # claim(r6=HW) -> r0=1 ok, r0=0 failed (status written to HW+0x38).
    # Sets r5=SPIM, r7=TXBUF.
    claim = b.code('p234_claim', [
        'push {r4,lr}',
        f'ldr r0,=0x2300bb78', f'ldr r1,={TXBUF:#x}',
        'ldr r2,[r0,#4]', 'cmp r2,r1', 'bne bad_dma',
        'adds r1,#20', 'ldr r2,[r0]', 'cmp r2,r1', 'bne bad_dma',
        '.hword 0xf3ef,0x8310', 'cpsid i',
        f'ldr r0,={DF78:#x}', 'ldr r1,[r0]', 'cmp r1,#0', 'bne busy',
        f'ldr r2,={E1EC:#x}', 'ldrb r1,[r2]', 'cmp r1,#0', 'bne busy',
        f'ldr r1,={F37D:#x}', 'ldrb r1,[r1]', 'cmp r1,#1', 'bne not_ready',
        'movs r1,#1', 'str r1,[r0]', 'strb r1,[r2]',
        '.hword 0xf383,0x8810',
        f'ldr r5,={SPIM:#x}', f'ldr r7,={TXBUF:#x}',
        f'ldr r0,={TIMER130:#x}', 'movs r1,#1', 'str r1,[r0,#4]',
        # Stock END IRQ off before touching events; CS high before the reset.
        'movs r1,#4', 'str.w r1,[r5,#0x308]', 'dsb sy',
        f'ldr r0,={GPIO:#x}', 'movs r1,#0x80', 'str r1,[r0,#4]',
        f'bl #{reset:#x}',
        'str.w r7,[r5,#0x73c]', 'add r0,r7,#20', 'str.w r0,[r5,#0x704]',
        'movs r0,#6', f'bl #{delay:#x}',
        'movs r0,#1', 'pop {r4,pc}',
        'busy:', '.hword 0xf383,0x8810', 'movs r0,#8', 'b fail_st',
        'not_ready:', '.hword 0xf383,0x8810', 'movs r0,#10', 'b fail_st',
        'bad_dma:', 'movs r0,#9',
        'fail_st:', 'strb r0,[r6,#0x38]', 'movs r0,#0', 'pop {r4,pc}', '.ltorg',
    ])
    # finish(r0=do_replay, r6=HW, r5=SPIM) -> restores SPIM/ICPR/E1EC/replay/DF78/TIMER130.
    # Returns r0 = final status byte from HW+0x38. The SPIM always ends enabled
    # with the stock END interrupt re-armed, whichever path the probe took.
    finish = b.code('p234_finish', [
        'push {r4,lr}', 'mov r4,r0',
        f'ldr r0,={GPIO:#x}', 'movs r1,#0x80', 'str r1,[r0,#4]',
        f'bl #{reset:#x}',
        'movs r0,#0', 'str.w r0,[r5,#0x708]', 'str.w r0,[r5,#0x740]',
        'movs r0,#4', 'str.w r0,[r5,#0x304]',
        f'ldr r1,={ICPR5:#x}', 'movs r0,#32', 'str r0,[r1]',
        f'ldr r1,={E1EC:#x}', 'movs r0,#0', 'strb r0,[r1]',
        'cmp r4,#0', 'beq skip_replay',
        f'bl #{REPLAY:#x}', 'cmp r0,#0', 'bne replay_ok',
        'ldrb r0,[r6,#0x38]', 'cmp r0,#1', 'itt eq', 'moveq r0,#6', 'strbeq r0,[r6,#0x38]',
        'b skip_replay',
        'replay_ok:',
        f'ldr r1,={F37D:#x}', 'movs r0,#1', 'strb r0,[r1]',
        'skip_replay:',
        f'ldr r1,={DF78:#x}', 'movs r0,#0', 'str r0,[r1]',
        f'ldr r1,={TIMER130:#x}', 'movs r0,#1', 'str r0,[r1]',
        'ldrb r0,[r6,#0x38]', 'pop {r4,pc}', '.ltorg',
    ])
    return claim, finish


def _build_reinit(b, bank0, claim, finish):
    return b.code('p234_reinit', [
        'push {r4-r7,lr}',
        f'ldr r6,={HW:#x}',
        'movs r0,#1', 'strb r0,[r6,#0x38]',
        f'bl #{claim:#x}', 'cmp r0,#0', 'beq ri_fail',
        f'bl #{bank0:#x}', 'cmp r0,#0', 'beq ri_bank',
        'movs r0,#1', f'bl #{finish:#x}',
        'cmp r0,#1', 'bne ri_fail',
        'movs r0,#1', 'pop {r4-r7,pc}',
        'ri_bank:', 'movs r0,#5', 'strb r0,[r6,#0x38]', 'movs r0,#0', f'bl #{finish:#x}',
        'ri_fail:', 'movs r0,#0', 'pop {r4-r7,pc}', '.ltorg',
    ])


def _build_sweep(b, delay, wr, rd):
    # sweep(sp=frame, r5=SPIM, r6=HW, r7=TXBUF) -> r0=0 ok / 4 spi_fail
    # Frame layout: [sp+1]=bank, [sp+2]=start_reg, [sp+3]=samples, [sp+4]=gap_us,
    #               [sp+8]=count(u16, 1..32), [sp+21]=hits
    # Writes (reg, changes) pairs into HW+0x48..0x67 (max 16 hits).
    return b.code('p234_sweep', [
        'push {r4,r8-r11,lr}',
        'mov r4,r0',                        # r4 = caller frame ptr
        'ldrb r8,[r4,#2]',                  # cur_reg
        'ldrh r9,[r4,#8]',                  # remaining regs
        'movs r10,#0',                      # hits
        'sw_reg:',
        'cmp r9,#0', 'beq sw_ok',
        'cmp r8,#0x7e', 'bhi sw_ok',        # never touch 0x7f
        # Read baseline
        'mov r0,r8', f'bl #{rd:#x}', 'cmp r1,#0', 'bne sw_fail',
        'mov r11,r0',                       # prev
        'ldrb r0,[r4,#3]',                  # samples per reg
        'subs r0,#1', 'push {r0}',          # loop count on stack
        'movs r0,#0', 'push {r0}',          # changes on stack
        'sw_samp:',
        'ldr r0,[sp,#4]', 'cmp r0,#0', 'beq sw_sdone',
        'subs r0,#1', 'str r0,[sp,#4]',
        'ldrb r0,[r4,#4]', f'bl #{delay:#x}',
        'mov r0,r8', f'bl #{rd:#x}', 'cmp r1,#0', 'bne sw_sfail',
        'cmp r0,r11', 'beq sw_samp',
        'mov r11,r0',
        'ldr r0,[sp]', 'cmp r0,#255', 'it lo', 'addlo r0,#1', 'str r0,[sp]',
        'b sw_samp',
        'sw_sfail:', 'add sp,#8', 'b sw_fail',
        'sw_sdone:',
        'pop {r0,r1}',                      # r0=changes, r1=scratch
        'ldrb r2,[r4,#22]', 'adds r2,#1', 'strb r2,[r4,#22]',
        'cmp r0,#0', 'beq sw_next',
        'cmp r10,#16', 'bhs sw_next',
        'add r2,r6,#0x48', 'lsls r3,r10,#1',
        'strb r8,[r2,r3]', 'adds r3,#1', 'strb r0,[r2,r3]',
        'adds r10,#1', 'strb r10,[r4,#21]',
        'sw_next:',
        'adds r8,#1', 'subs r9,#1', 'b sw_reg',
        'sw_ok:', 'movs r0,#0', 'pop {r4,r8-r11,pc}',
        'sw_fail:', 'movs r0,#4', 'pop {r4,r8-r11,pc}', '.ltorg',
    ])


def _w(ops):
    # Keystone can widen forward short branches without re-resolving earlier
    # absolute BL targets; emit explicit wide branches for local labels.
    import re
    out = []
    for op in ops:
        m = re.fullmatch(r'(b|beq|bne|bhi|blo|bhs|bls)\s+([a-z_][a-z0-9_]*)', op)
        out.append(f'{m.group(1)}.w {m.group(2)}' if m else op)
    return out


def _build_burst_ops(b, delay, wr, burst):
    # op 5: burst pair — 3-byte partial burst [reg,0,0] -> delay gap_us -> 7-byte full burst [reg,0*6].
    # Writes p3[0..2] to HW+0x48..0x4A and p7[0..6] to HW+0x4C..0x52.
    # Sets frame+16 = t_end1 (u16), frame+18 = t_end2 (u16), done = 2,
    # frame+24..27 = p3[2], p7[2], p3[1], p7[1].
    op5 = b.code('p234_op5', _w([
        'push {lr}', 'mov r4,r0',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'str r0,[r4,#12]',
        'ldrb r0,[r4,#2]', 'movs r1,#3', f'bl #{burst:#x}', 'cmp r0,#0', 'beq o5_fail',
        'ldr r0,[r4,#12]', 'subs r1,r1,r0', 'movw r0,#0xffff', 'cmp r1,r0', 'it hi', 'movhi r1,r0',
        'strh r1,[r4,#16]',
        'ldrb r0,[r7,#20]', 'strb r0,[r6,#0x48]',
        'ldrb r0,[r7,#21]', 'strb r0,[r6,#0x49]', 'strb r0,[r4,#26]',
        'ldrb r0,[r7,#22]', 'strb r0,[r6,#0x4a]', 'strb r0,[r4,#24]',
        'ldrb r0,[r4,#4]', 'cmp r0,#0', 'beq o5_nogap', f'bl #{delay:#x}',
        'o5_nogap:',
        'ldrb r0,[r4,#2]', 'movs r1,#7', f'bl #{burst:#x}', 'cmp r0,#0', 'beq o5_fail',
        'ldr r0,[r4,#12]', 'subs r1,r1,r0', 'movw r0,#0xffff', 'cmp r1,r0', 'it hi', 'movhi r1,r0',
        'strh r1,[r4,#18]',
        'movs r2,#0',
        'o5_cp:', 'add r3,r7,#20', 'ldrb r0,[r3,r2]', 'add r3,r6,#0x4c', 'strb r0,[r3,r2]',
        'adds r2,#1', 'cmp r2,#7', 'blo o5_cp',
        'ldrb r0,[r7,#21]', 'strb r0,[r4,#27]',
        'ldrb r0,[r7,#22]', 'strb r0,[r4,#25]',
        'movs r0,#2', 'strb r0,[r4,#22]',
        'ldrb r0,[r4,#24]', 'lsrs r0,r0,#7',
        'ldrb r1,[r4,#25]', 'lsrs r1,r1,#7', 'adds r0,r0,r1', 'strb r0,[r4,#21]',
        'movs r0,#0', 'pop {pc}',
        'o5_fail:', 'movs r0,#4', 'pop {pc}', '.ltorg',
    ]))
    # op 6: burst scan — repeatedly read 3-byte partial burst [reg,0,0], record 0->1
    # timestamps of RX[1] bit7 (up to 16 edges). In raw mode (flags&2), store first 16
    # (RX[1], RX[2]) pairs in HW+0x48..0x67.
    op6 = b.code('p234_op6', _w([
        'push {lr}', 'mov r4,r0',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'str r0,[r4,#12]',
        'mov.w r8,#0', 'mov.w r9,#0',   # r8=sample idx, r9=prev RX[1] bit7 (0/1)
        'o6_top:',
        'ldrb r0,[r4,#3]', 'cmp r8,r0', 'bhs o6_done',
        'ldrb r0,[r4,#2]', 'movs r1,#3', f'bl #{burst:#x}', 'cmp r0,#0', 'beq o6_fail',
        'ldr r0,[r4,#12]', 'subs r1,r1,r0',
        'movw r0,#0xffff', 'cmp r1,r0', 'it hi', 'movhi r1,r0', 'mov r10,r1',
        'ldrb r2,[r7,#21]', 'ldrb r3,[r7,#22]',   # r2=RX[1], r3=RX[2]
        'add r0,r8,#1', 'strb r0,[r4,#22]',
        'strb.w r2,[r4,#25]',
        'ldrb r0,[r4,#26]', 'cmp r2,r0', 'it lo', 'strblo.w r2,[r4,#26]',
        'ldrb r0,[r4,#27]', 'cmp r2,r0', 'it hi', 'strbhi.w r2,[r4,#27]',
        'cmp r8,#0', 'bne o6_not0',
        'strb.w r2,[r4,#24]',
        'o6_not0:',
        'ldrb r0,[r4,#5]', 'tst r0,#2', 'beq o6_edges',
        'cmp r8,#16', 'bhs o6_edges',
        'add r1,r6,#0x48', 'lsls r0,r8,#1', 'strb r2,[r1,r0]', 'adds r0,#1', 'strb r3,[r1,r0]',
        'o6_edges:',
        'lsrs r1,r2,#7',   # cur RX[1] bit7 (0/1)
        'cmp r8,#0', 'beq o6_save_prev',
        'cmp r9,#0', 'bne o6_save_prev',
        'cmp r1,#1', 'bne o6_save_prev',
        'ldrb r0,[r4,#21]', 'cmp r0,#255', 'it lo', 'addlo r0,#1', 'strb r0,[r4,#21]',
        'ldrb r0,[r4,#5]', 'tst r0,#2', 'bne o6_save_prev',
        'ldrb r0,[r4,#23]', 'cmp r0,#16', 'bhs o6_save_prev',
        'add r2,r6,#0x48', 'lsls r3,r0,#1', 'strh.w r10,[r2,r3]',
        'adds r0,#1', 'strb r0,[r4,#23]',
        'o6_save_prev:',
        'mov r9,r1',
        'ldrb r0,[r4,#4]', 'cmp r0,#0', 'beq o6_nogap', f'bl #{delay:#x}',
        'o6_nogap:',
        'add r8,r8,#1', 'b o6_top',
        'o6_done:', 'movs r0,#0', 'pop {pc}',
        'o6_fail:', 'movs r0,#4', 'pop {pc}', '.ltorg',
    ]))
    # op 7: post-frame write window — wait for 0x16 burst RX[1] bit7 0->1 edge,
    # delay arg0 us, write 07:42=arg1, switch back to frame[1] bank, then scan 0x17
    # via normal loop (caller invokes loop after op7 returns 0).
    op7 = b.code('p234_op7', _w([
        'push {lr}', 'mov r4,r0',
        # Flush any latched motion first via a 7-byte read, then poll 3-byte bursts for 0->1.
        'ldrb r0,[r4,#2]', 'movs r1,#7', f'bl #{burst:#x}', 'cmp r0,#0', 'beq o7_fail',
        'mov.w r8,#0', 'mov.w r9,#128',
        'o7_wait:',
        'ldrb r0,[r4,#2]', 'movs r1,#3', f'bl #{burst:#x}', 'cmp r0,#0', 'beq o7_fail',
        'ldrb r2,[r7,#21]', 'lsrs r2,r2,#7',
        'cmp r8,#0', 'bne o7_hit',
        'cmp r2,#0', 'beq o7_seen0',
        # Still 1 on first poll; flush once with 7-byte read and count down.
        'ldrb r0,[r4,#2]', 'movs r1,#7', f'bl #{burst:#x}', 'cmp r0,#0', 'beq o7_fail',
        'subs r9,#1', 'beq o7_noedge', 'b o7_wait',
        'o7_seen0:', 'mov.w r8,#1', 'subs r9,#1', 'beq o7_noedge', 'b o7_wait',
        'o7_hit:',
        'cmp r2,#1', 'beq o7_edge',
        'subs r9,#1', 'beq o7_noedge', 'b o7_wait',
        'o7_edge:',
        'str r1,[r4,#12]',                  # t_start = GRTC of motion 0->1 END
        'ldrh r0,[r4,#8]', f'bl #{delay:#x}',
        'movs r0,#0x7f', 'movs r1,#7', f'bl #{wr:#x}', 'cmp r0,#0', 'beq o7_fail',
        'movs r0,#0x42', 'ldrh r1,[r4,#10]', f'bl #{wr:#x}', 'cmp r0,#0', 'beq o7_fail',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'ldr r1,[r4,#12]', 'subs r0,r0,r1',
        'movw r1,#0xffff', 'cmp r0,r1', 'it hi', 'movhi r0,r1', 'strh r0,[r4,#18]',
        'subs r0,#14', 'it lo', 'movlo r0,#0', 'strh r0,[r4,#16]',
        'ldrb r1,[r4,#1]', 'movs r0,#0x7f', f'bl #{wr:#x}', 'cmp r0,#0', 'beq o7_fail',
        'movs r0,#0x17', 'strb r0,[r4,#2]',
        'movs r0,#0', 'pop {pc}',
        'o7_noedge:', 'movs r0,#7', 'pop {pc}',
        'o7_fail:', 'movs r0,#4', 'pop {pc}', '.ltorg',
    ]))
    return op5, op6, op7


def _build_sync_helpers(b, wr, rd):
    # Shared public-sync setup. Leaves the sensor in Bank 0 and does NOT write
    # 06:53/62 so op3 can choose between the public 3/3 values and the W233
    # original cfg_apply overwrite.
    common = b.code('p234_sync_common', _w([
        'push {lr}',
        # Self-contained: callers may arrive in Bank 7 (op8 gate-train).
        'movs r0,#0x7f', 'movs r1,#0', f'bl #{wr:#x}', 'cmp r0,#0', 'beq sc_fail',
        'movs r0,#0x40', f'bl #{rd:#x}', 'cmp r1,#0', 'bne sc_fail',
        'orr r0,r0,#0x80', 'mov r1,r0', 'movs r0,#0x40', f'bl #{wr:#x}',
        'cmp r0,#0', 'beq sc_fail',
        'movs r0,#0x7f', 'movs r1,#0x0d', f'bl #{wr:#x}', 'cmp r0,#0', 'beq sc_fail',
        'movs r0,#0x48', 'movs r1,#0xfc', f'bl #{wr:#x}', 'cmp r0,#0', 'beq sc_fail',
        'movs r0,#0x7f', 'movs r1,#6', f'bl #{wr:#x}', 'cmp r0,#0', 'beq sc_fail',
        'movs r0,#0x6d', 'movs r1,#0x8f', f'bl #{wr:#x}', 'cmp r0,#0', 'beq sc_fail',
        'movs r0,#0x6e', 'movs r1,#0x70', f'bl #{wr:#x}', 'cmp r0,#0', 'beq sc_fail',
        'movs r0,#0x7f', 'movs r1,#0', f'bl #{wr:#x}', 'cmp r0,#0', 'beq sc_fail',
        'movs r0,#0', 'pop {pc}',
        'sc_fail:', 'movs r0,#4', 'pop {pc}', '.ltorg',
    ]))
    # Full public sync state used by op1/op2: 06:53=06:62=3, 07:42=19,
    # 07:40=40. Leaves Bank 0 so the caller can select its scan bank.
    fast = b.code('p234_sync_fast', _w([
        'push {lr}',
        f'bl #{common:#x}', 'cmp r0,#0', 'bne sf_fail',
        'movs r0,#0x7f', 'movs r1,#6', f'bl #{wr:#x}', 'cmp r0,#0', 'beq sf_fail',
        'movs r0,#0x53', 'movs r1,#3', f'bl #{wr:#x}', 'cmp r0,#0', 'beq sf_fail',
        'movs r0,#0x62', 'movs r1,#3', f'bl #{wr:#x}', 'cmp r0,#0', 'beq sf_fail',
        'movs r0,#0x7f', 'movs r1,#7', f'bl #{wr:#x}', 'cmp r0,#0', 'beq sf_fail',
        'movs r0,#0x42', 'movs r1,#0x19', f'bl #{wr:#x}', 'cmp r0,#0', 'beq sf_fail',
        'movs r0,#0x40', 'movs r1,#0x40', f'bl #{wr:#x}', 'cmp r0,#0', 'beq sf_fail',
        'movs r0,#0x7f', 'movs r1,#0', f'bl #{wr:#x}', 'cmp r0,#0', 'beq sf_fail',
        'movs r0,#0', 'pop {pc}',
        'sf_fail:', 'movs r0,#4', 'pop {pc}', '.ltorg',
    ]))
    return common, fast


def _build_train_cfg(b, wr, sync_common):
    """Sync configuration for op8, chosen by flags bit3/bit4.

    Leaves Bank 0.  bit3 only -> public sync 03/03, 8F/70, 07:42=19.
    bit3+bit4 -> W233 original 05/05, 8F/70, 07:42=14.
    """
    return b.code('p234_train_cfg', _w([
        'push {lr}',
        f'bl #{sync_common:#x}', 'cmp r0,#0', 'bne tc_fail',
        'ldrb r1,[r4,#5]', 'tst r1,#0x10', 'beq tc_public',
        # W233 original final state: dividers 5/5 and U=0x14.
        'movs r0,#0x7f', 'movs r1,#6', f'bl #{wr:#x}', 'cmp r0,#0', 'beq tc_fail',
        'movs r0,#0x53', 'movs r1,#5', f'bl #{wr:#x}', 'cmp r0,#0', 'beq tc_fail',
        'movs r0,#0x62', 'movs r1,#5', f'bl #{wr:#x}', 'cmp r0,#0', 'beq tc_fail',
        'movs r0,#0x7f', 'movs r1,#7', f'bl #{wr:#x}', 'cmp r0,#0', 'beq tc_fail',
        'movs r0,#0x42', 'movs r1,#0x14', f'bl #{wr:#x}', 'cmp r0,#0', 'beq tc_fail',
        'b tc_resume',
        'tc_public:',
        # Public sync state: dividers 3/3 and U=0x19.
        'movs r0,#0x7f', 'movs r1,#6', f'bl #{wr:#x}', 'cmp r0,#0', 'beq tc_fail',
        'movs r0,#0x53', 'movs r1,#3', f'bl #{wr:#x}', 'cmp r0,#0', 'beq tc_fail',
        'movs r0,#0x62', 'movs r1,#3', f'bl #{wr:#x}', 'cmp r0,#0', 'beq tc_fail',
        'movs r0,#0x7f', 'movs r1,#7', f'bl #{wr:#x}', 'cmp r0,#0', 'beq tc_fail',
        'movs r0,#0x42', 'movs r1,#0x19', f'bl #{wr:#x}', 'cmp r0,#0', 'beq tc_fail',
        'tc_resume:',
        'movs r0,#0x40', 'movs r1,#0x40', f'bl #{wr:#x}', 'cmp r0,#0', 'beq tc_fail',
        'movs r0,#0x7f', 'movs r1,#0', f'bl #{wr:#x}', 'cmp r0,#0', 'beq tc_fail',
        'movs r0,#0', 'pop {pc}',
        'tc_fail:', 'movs r0,#4', 'pop {pc}', '.ltorg',
    ]))


def _build_gate_train(b, wr, rd, train_cfg):
    """op8: release -> wait first edge -> pause -> scan while paused -> next."""
    return b.code('p234_gate_train', _w([
        'push {r4,r8-r11,lr}',
        'sub sp,#24',
        'mov r4,r0',
        'ldrh r11,[r4,#10]',          # cycle count (r12 is clobbered by delay)
        'ldrh r9,[r4,#8]',            # interval us
        'ldrb r1,[r4,#5]', 'tst r1,#8', 'beq gt_cfg_ok',
        f'bl #{train_cfg:#x}', 'cmp r0,#0', 'bne gt_fail',
        'gt_cfg_ok:',
        # Keep the target register in Bank 7. 07:40 is also in Bank 7.
        'movs r0,#0x7f', 'movs r1,#7', f'bl #{wr:#x}', 'cmp r0,#0', 'beq gt_fail',
        # Initial pause so the first release has a known state.
        'movs r0,#0x40', 'movs r1,#0x41', f'bl #{wr:#x}', 'cmp r0,#0', 'beq gt_fail',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'str r0,[sp,#0]', 'str r0,[r4,#12]',
        'mov.w r8,#0',
        'mov.w r10,#0',
        'gt_cycle:',
        'cmp r8,r11', 'bhs.w gt_done',
        # target = start + cycle * interval
        'ldr r0,[sp,#0]', 'mul r1,r8,r9', 'adds r1,r0,r1',
        'gt_wait:',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'cmp r0,r1', 'blo gt_wait',
        'adds r2,r1,r9', 'str r2,[sp,#4]',   # next target
        # Release the frame engine.
        'movs r0,#0x40', 'movs r1,#0x40', f'bl #{wr:#x}', 'cmp r0,#0', 'beq gt_fail',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'str r0,[sp,#8]',
        'ldr r1,[sp,#0]', 'subs r0,r0,r1',
        'movw r2,#0xffff', 'cmp r0,r2', 'it hi', 'movhi r0,r2',
        'strh r0,[r4,#18]',                 # last release offset
        'cmp.w r8,#0', 'bne gt_not_first',
        'strh r0,[r4,#16]',                 # first release offset
        'gt_not_first:',
        'movs r0,#0', 'str r0,[sp,#12]',    # first-edge latency, 0 = none
        # Baseline while running.
        'ldrb r0,[r4,#2]', f'bl #{rd:#x}', 'cmp r1,#0', 'bne gt_fail',
        'str r0,[sp,#16]',
        # Run until the first change or until the pre-pause deadline.
        'gt_run:',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'ldr r1,[sp,#4]', 'subs r1,#24',
        'cmp r0,r1', 'bhs.w gt_pause',
        'ldrb r0,[r4,#2]', f'bl #{rd:#x}', 'cmp r1,#0', 'bne gt_fail',
        'ldr r1,[sp,#16]', 'cmp r0,r1', 'beq.w gt_run',
        'str r0,[sp,#16]',
        'add r10,#1',
        # Latency is measured from the write-complete release marker.
        f'ldr r1,={GRTC:#x}', 'ldr r1,[r1]', 'ldr r2,[sp,#8]', 'subs r1,r1,r2',
        'movw r0,#0xffff', 'cmp r1,r0', 'it hi', 'movhi r1,r0',
        'str r1,[sp,#12]',
        # Pause immediately after the first observed frame.
        'gt_pause:',
        'movs r0,#0x40', 'movs r1,#0x41', f'bl #{wr:#x}', 'cmp r0,#0', 'beq gt_fail',
        # Re-baseline after entering pause; a pause-state value change is not a frame.
        'ldrb r0,[r4,#2]', f'bl #{rd:#x}', 'cmp r1,#0', 'bne gt_fail',
        'str r0,[sp,#16]',
        'gt_paused:',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'ldr r1,[sp,#4]', 'subs r1,#24',
        'cmp r0,r1', 'bhs.w gt_store',
        'ldrb r0,[r4,#2]', f'bl #{rd:#x}', 'cmp r1,#0', 'bne gt_fail',
        'ldr r1,[sp,#16]', 'cmp r0,r1', 'beq.w gt_paused',
        'str r0,[sp,#16]', 'add r10,#1',
        'b.w gt_paused',
        'gt_store:',
        'add r0,r6,#0x48', 'lsls r1,r8,#1', 'ldr r2,[sp,#12]', 'strh r2,[r0,r1]',
        'add r8,r8,#1', 'b.w gt_cycle',
        'gt_done:',
        'cmp r10,#255', 'it hi', 'movhi r10,#255', 'strb r10,[r4,#21]',
        'strb r11,[r4,#22]',
        'movs r0,#0', 'b gt_out',
        'gt_fail:', 'movs r0,#4',
        'gt_out:',
        'add sp,#24', 'pop {r4,r8-r11,pc}', '.ltorg',
    ]))


def _build_pause_read(b, delay, wr, rd, burst, train_cfg):
    """op9: one release, wait first frame, then read Motion_Burst either
    before pausing (flags bit5 clear) or after pausing + arg1 delay.

    Result window at HW+0x48: RX[0..6] at +0..6, order bit at +7.
    frame+16 = first-edge latency, frame+18 = read-end latency (u16 each).
    """
    return b.code('p234_pause_read', _w([
        'push {r4,r8-r11,lr}',
        'sub sp,#24',
        'mov r4,r0',
        'ldrb r1,[r4,#5]', 'tst r1,#8', 'beq pr_cfg_ok',
        f'bl #{train_cfg:#x}', 'cmp r0,#0', 'bne pr_fail',
        'pr_cfg_ok:',
        'movs r0,#0x7f', 'movs r1,#7', f'bl #{wr:#x}', 'cmp r0,#0', 'beq pr_fail',
        # Clean release: pause first, then release.  times start at release.
        'movs r0,#0x40', 'movs r1,#0x41', f'bl #{wr:#x}', 'cmp r0,#0', 'beq pr_fail',
        'movs r0,#0x40', 'movs r1,#0x40', f'bl #{wr:#x}', 'cmp r0,#0', 'beq pr_fail',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'str r0,[sp,#8]', 'str r0,[r4,#12]',
        # Baseline and timeout.
        'ldrb r0,[r4,#2]', f'bl #{rd:#x}', 'cmp r1,#0', 'bne pr_fail',
        'mov r8,r0',
        'ldrh r9,[r4,#8]',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'str r0,[sp,#0]',
        'pr_wait:',
        'ldrb r0,[r4,#2]', f'bl #{rd:#x}', 'cmp r1,#0', 'bne pr_fail',
        'cmp r0,r8', 'bne pr_edge',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'ldr r1,[sp,#0]', 'subs r0,r0,r1',
        'cmp r0,r9', 'bhs pr_noedge',
        'b pr_wait',
        'pr_edge:',
        # First-edge latency from release.
        f'ldr r1,={GRTC:#x}', 'ldr r1,[r1]', 'ldr r2,[sp,#8]', 'subs r1,r1,r2',
        'movw r0,#0xffff', 'cmp r1,r0', 'it hi', 'movhi r1,r0',
        'str r1,[sp,#12]', 'strh r1,[r4,#16]',
        # bit5: 0 = read then pause; 1 = pause, delay arg1, then read.
        'ldrb r0,[r4,#5]', 'tst r0,#0x20', 'beq pr_read_first',
        'movs r0,#0x40', 'movs r1,#0x41', f'bl #{wr:#x}', 'cmp r0,#0', 'beq pr_fail',
        'ldrh r0,[r4,#10]', f'bl #{delay:#x}',
        'b pr_burst',
        'pr_read_first:',
        'pr_burst:',
        'movs r0,#0x16', 'movs r1,#7', f'bl #{burst:#x}', 'cmp r0,#0', 'beq pr_fail',
        # Read-end latency from release.
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'ldr r1,[sp,#8]', 'subs r0,r0,r1',
        'movw r1,#0xffff', 'cmp r0,r1', 'it hi', 'movhi r0,r1',
        'strh r0,[r4,#18]',
        # Save RX[0..6] immediately; a later write would overwrite RXBUF.
        'add r3,r6,#0x48',
        'ldrb r0,[r7,#20]', 'strb r0,[r3,#0]',
        'ldrb r0,[r7,#21]', 'strb r0,[r3,#1]',
        'ldrb r0,[r7,#22]', 'strb r0,[r3,#2]',
        'ldrb r0,[r7,#23]', 'strb r0,[r3,#3]',
        'ldrb r0,[r7,#24]', 'strb r0,[r3,#4]',
        'ldrb r0,[r7,#25]', 'strb r0,[r3,#5]',
        'ldrb r0,[r7,#26]', 'strb r0,[r3,#6]',
        'ldrb r0,[r4,#5]', 'lsrs r0,r0,#5', 'and r0,r0,#1', 'strb r0,[r3,#7]',
        # For read-before-pause, pause after the burst and RX save.
        'ldrb r0,[r4,#5]', 'tst r0,#0x20', 'bne pr_paused',
        'movs r0,#0x40', 'movs r1,#0x41', f'bl #{wr:#x}', 'cmp r0,#0', 'beq pr_fail',
        'pr_paused:',
        'movs r0,#1', 'strb r0,[r4,#21]', 'strb r0,[r4,#22]',
        'movs r0,#0', 'b pr_out',
        'pr_noedge:',
        'movs r0,#0x40', 'movs r1,#0x41', f'bl #{wr:#x}', 'cmp r0,#0', 'beq pr_fail',
        'movs r0,#7', 'b pr_out',
        'pr_fail:', 'movs r0,#4',
        'pr_out:',
        'add sp,#24', 'pop {r4,r8-r11,pc}', '.ltorg',
    ]))


def _build_cycle_read(b, delay, wr, rd, burst, train_cfg):
    """op10: repeated release -> first frame -> 7B Motion_Burst -> pause.

    Up to four cycles; each 8-byte result record at HW+0x48 is
    '<HBBhh' = first-edge latency, RX[1], RX[2], dx, dy.  flags bit5 chooses
    pause-before-read; gap_us carries the post-pause delay.  The host sets
    flags bit2 so the stock recipe is replayed even though op10 is not in the
    probe's built-in forced-replay list.
    """
    return b.code('p234_cycle_read', _w([
        'push {r4,r8-r11,lr}',
        'sub sp,#32',
        'mov r4,r0',
        'ldrh r11,[r4,#10]',          # cycle count
        'cmp r11,#1', 'it lo', 'movlo r11,#1',
        'cmp r11,#4', 'it hi', 'movhi r11,#4',
        'ldrh r9,[r4,#8]',            # interval
        'cmp r9,#200', 'it lo', 'movlo r9,#200',
        'movw r0,#2000', 'cmp r9,r0', 'it hi', 'movhi r9,r0',
        'ldrb r1,[r4,#5]', 'tst r1,#8', 'beq cr_cfg_ok',
        f'bl #{train_cfg:#x}', 'cmp r0,#0', 'bne cr_fail',
        'cr_cfg_ok:',
        'movs r0,#0x7f', 'movs r1,#7', f'bl #{wr:#x}', 'cmp r0,#0', 'beq cr_fail',
        'movs r0,#0x40', 'movs r1,#0x41', f'bl #{wr:#x}', 'cmp r0,#0', 'beq cr_fail',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'str r0,[sp,#0]', 'str r0,[r4,#12]',
        'mov.w r8,#0',
        'mov.w r10,#0',
        'cr_cycle:',
        'cmp r8,r11', 'bhs.w cr_done',
        # target and next target
        'ldr r0,[sp,#0]', 'mul r1,r8,r9', 'adds r1,r0,r1', 'str r1,[sp,#20]',
        'cr_wait:',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'cmp r0,r1', 'blo cr_wait',
        'adds r2,r1,r9', 'str r2,[sp,#4]',
        # release
        'movs r0,#0x40', 'movs r1,#0x40', f'bl #{wr:#x}', 'cmp r0,#0', 'beq cr_fail',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'str r0,[sp,#8]',
        'ldr r1,[sp,#0]', 'subs r0,r0,r1',
        'movw r2,#0xffff', 'cmp r0,r2', 'it hi', 'movhi r0,r2',
        'strh r0,[r4,#18]',
        'cmp.w r8,#0', 'bne cr_not_first',
        'strh r0,[r4,#16]',
        'cr_not_first:',
        # baseline and first-edge scan
        'movs r0,#0', 'str r0,[sp,#12]',
        'ldrb r0,[r4,#2]', f'bl #{rd:#x}', 'cmp r1,#0', 'bne cr_fail',
        'str r0,[sp,#16]',
        'cr_run:',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'ldr r1,[sp,#4]', 'subs r1,#80',
        'cmp r0,r1', 'bhs.w cr_noedge',
        'ldrb r0,[r4,#2]', f'bl #{rd:#x}', 'cmp r1,#0', 'bne cr_fail',
        'ldr r1,[sp,#16]', 'cmp r0,r1', 'beq.w cr_run',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'ldr r1,[sp,#8]', 'subs r0,r0,r1',
        'movw r1,#0xffff', 'cmp r0,r1', 'it hi', 'movhi r0,r1',
        'str r0,[sp,#12]',
        # Order: bit5 => pause, delay gap_us, then read.
        'ldrb r0,[r4,#5]', 'tst r0,#0x20', 'beq cr_burst',
        'movs r0,#0x40', 'movs r1,#0x41', f'bl #{wr:#x}', 'cmp r0,#0', 'beq cr_fail',
        'ldrb r0,[r4,#4]', f'bl #{delay:#x}',
        'cr_burst:',
        'movs r0,#0x16', 'movs r1,#7', f'bl #{burst:#x}', 'cmp r0,#0', 'beq cr_fail',
        # Compact record: latency, RX1, RX2, dx, dy.
        'add r3,r6,#0x48', 'lsls r2,r8,#3', 'add r3,r3,r2',
        'ldr r2,[sp,#12]', 'strh r2,[r3,#0]',
        'ldrb r2,[r7,#21]', 'strb r2,[r3,#2]',
        'ldrb r2,[r7,#22]', 'strb r2,[r3,#3]',
        'ldrb r2,[r7,#23]', 'ldrb r0,[r7,#24]', 'orr r2,r2,r0,lsl #8', 'strh r2,[r3,#4]',
        'ldrb r2,[r7,#25]', 'ldrb r0,[r7,#26]', 'orr r2,r2,r0,lsl #8', 'strh r2,[r3,#6]',
        # Read-before-pause still has to pause after the burst.
        'ldrb r0,[r4,#5]', 'tst r0,#0x20', 'bne.w cr_edge_done',
        'movs r0,#0x40', 'movs r1,#0x41', f'bl #{wr:#x}', 'cmp r0,#0', 'beq cr_fail',
        'b.w cr_edge_done',
        'cr_noedge:',
        'movs r0,#0x40', 'movs r1,#0x41', f'bl #{wr:#x}', 'cmp r0,#0', 'beq cr_fail',
        'b.w cr_next',
        'cr_edge_done:',
        'add r10,#1',
        'cr_next:',
        'add r8,r8,#1', 'b.w cr_cycle',
        'cr_done:',
        'strb r10,[r4,#21]', 'strb r11,[r4,#22]',
        'movs r0,#0', 'b cr_out',
        'cr_fail:', 'movs r0,#4',
        'cr_out:',
        'add sp,#32', 'pop {r4,r8-r11,pc}', '.ltorg',
    ]))


def _build_probe(b, delay, wr, rd, claim, finish, sweep, bank0, op5, op6, op7,
                 sync_common, sync_fast, train_cfg, gate, pause_read, cycle_read):
    # Split into p234_loop, p234_pulse, and p234_probe so each block stays
    # well inside a single FLASH_RECIPES pool. All share the caller's 32-byte
    # frame ptr and r5=SPIM, r6=HW, r7=TXBUF.
    loop = b.code('p234_loop', [
        'push {lr}',
        'mov r4,r0',
        'ldrb r0,[r4,#0]', 'cmp r0,#2', 'beq lp_ts_ok',
        'cmp r0,#1', 'beq lp_ts_ok',
        'cmp r0,#7', 'beq lp_ts_ok',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'str r0,[r4,#12]',
        'lp_ts_ok:',
        'mov.w r8,#0',
        'loop_top:',
        'ldrb r0,[r4,#3]', 'cmp r8,r0', 'bhs loop_done',
        'ldrb r0,[r4,#0]', 'cmp r0,#1', 'bne do_rd',
        'ldrb r0,[r4,#6]', 'cmp r0,#0', 'bne do_rd',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'ldr r1,[r4,#12]', 'subs r0,r0,r1',
        'ldrh r1,[r4,#8]', 'cmp r0,r1', 'blo do_rd',
        'movs r0,#0x7f', 'movs r1,#7', f'bl #{wr:#x}', 'cmp r0,#0', 'beq lp_fail',
        'movs r0,#0x40', 'movs r1,#0x40', f'bl #{wr:#x}', 'cmp r0,#0', 'beq lp_fail',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'ldr r1,[r4,#12]', 'subs r0,r0,r1', 'strh r0,[r4,#18]',
        'movs r0,#1', 'strb r0,[r4,#6]',
        'ldrb r1,[r4,#1]', 'movs r0,#0x7f', f'bl #{wr:#x}', 'cmp r0,#0', 'beq lp_fail',
        'do_rd:',
        'ldrb r0,[r4,#2]', f'bl #{rd:#x}', 'cmp r1,#0', 'bne lp_fail',
        'mov r9,r0',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'ldr r1,[r4,#12]', 'subs r0,r0,r1',
        'movw r1,#0xffff', 'cmp r0,r1', 'it hi', 'movhi r0,r1',
        'mov r10,r0',
        'add r1,r8,#1', 'strb r1,[r4,#22]',
        'strb.w r9,[r4,#25]',
        'ldrb r1,[r4,#26]', 'cmp r9,r1', 'it lo', 'strblo.w r9,[r4,#26]',
        'ldrb r1,[r4,#27]', 'cmp r9,r1', 'it hi', 'strbhi.w r9,[r4,#27]',
        'ldrb r1,[r4,#5]', 'tst r1,#2', 'beq chk_chg',
        'cmp r8,#32', 'bhs chk_chg',
        'add r2,r6,#0x48', 'strb.w r9,[r2,r8]',
        'chk_chg:',
        'cmp r8,#0', 'bne not_first',
        'strb.w r9,[r4,#24]', 'strb.w r9,[r4,#28]', 'b next_samp',
        'not_first:',
        'ldrb r1,[r4,#28]', 'cmp r9,r1', 'beq next_samp',
        'strb.w r9,[r4,#28]',
        'ldrb r1,[r4,#21]', 'cmp r1,#255', 'it lo', 'addlo r1,#1', 'strb r1,[r4,#21]',
        'ldrb r1,[r4,#5]', 'tst r1,#2', 'bne next_samp',
        'ldrb r1,[r4,#23]', 'cmp r1,#16', 'bhs next_samp',
        'add r2,r6,#0x48', 'lsls r3,r1,#1', 'strh.w r10,[r2,r3]',
        'adds r1,#1', 'strb r1,[r4,#23]',
        'next_samp:',
        'ldrb r0,[r4,#4]', 'cmp r0,#0', 'beq no_gap',
        f'bl #{delay:#x}',
        'no_gap:',
        'add r8,r8,#1', 'b loop_top',
        'loop_done:',
        'movs r0,#0', 'pop {pc}',
        'lp_fail:',
        'movs r0,#4', 'pop {pc}',
        '.ltorg',
    ])
    pulse = b.code('p234_pulse', [
        'push {lr}', 'mov r4,r0',
        'ldrb r0,[r4,#2]', f'bl #{rd:#x}', 'cmp r1,#0', 'bne p_fail',
        'mov r8,r0', 'mov.w r9,#64',
        'wait_edge:',
        'ldrb r0,[r4,#2]', f'bl #{rd:#x}', 'cmp r1,#0', 'bne p_fail',
        'cmp r0,r8', 'bne edge_hit',
        'subs r9,#1', 'bne wait_edge',
        'movs r0,#7', 'pop {pc}',
        'edge_hit:',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'str r0,[r4,#12]',
        'ldrh r0,[r4,#8]', f'bl #{delay:#x}',
        'movs r0,#0x7f', 'movs r1,#7', f'bl #{wr:#x}', 'cmp r0,#0', 'beq p_fail',
        'movs r0,#0x40', 'movs r1,#0x41', f'bl #{wr:#x}', 'cmp r0,#0', 'beq p_fail',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'ldr r1,[r4,#12]', 'subs r0,r0,r1', 'strh r0,[r4,#16]',
        'ldrh r0,[r4,#10]', f'bl #{delay:#x}',
        'movs r0,#0x40', 'movs r1,#0x40', f'bl #{wr:#x}', 'cmp r0,#0', 'beq p_fail',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'ldr r1,[r4,#12]', 'subs r0,r0,r1', 'strh r0,[r4,#18]',
        'ldrb r1,[r4,#1]', 'movs r0,#0x7f', f'bl #{wr:#x}', 'cmp r0,#0', 'beq p_fail',
        'movs r0,#0', 'pop {pc}',
        'p_fail:', 'movs r0,#4', 'pop {pc}', '.ltorg',
    ])
    setup = b.code('p234_setup', _w([
        'push {lr}', 'mov r4,r0',
        'movs r0,#0x7f', 'movs r1,#0', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        'movs r0,#0x17', f'bl #{rd:#x}', 'cmp r1,#0', 'bne s_fail',
        'strb r0,[r4,#7]',
        'ldrb r0,[r4,#0]',
        'cmp r0,#3', 'beq do_op3',
        'cmp r0,#1', 'beq do_op1',
        'cmp r0,#2', 'bne switch_bank',
        'ldrb r1,[r4,#5]', 'tst r1,#8', 'beq switch_bank',
        f'bl #{sync_fast:#x}', 'cmp r0,#0', 'bne s_fail',
        'b switch_bank',
        'do_op3:',
        # flags bit3: public PAW3950/3955 frame-sync initialization. It must
        # be entered before the 07:40 frame pulse; op3's normal U/slow-fast
        # path stays unchanged when bit3 is clear.
        'ldrb r1,[r4,#5]', 'tst r1,#8', 'beq op3_nosync_cfg',
        f'bl #{sync_common:#x}', 'cmp r0,#0', 'bne s_fail',
        # First write the public sync-table dividers exactly as W233 does.
        'movs r0,#0x7f', 'movs r1,#6', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        'movs r0,#0x53', 'movs r1,#3', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        'movs r0,#0x62', 'movs r1,#3', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        # flags bit4: emulate W233's legacy cfg_apply overwriting the two
        # dividers (arg1) after the sync table. Bank 6 is still selected.
        'ldrb r1,[r4,#5]', 'tst r1,#0x10', 'beq op3_u',
        'ldrh r2,[r4,#10]', 'cmp r2,#0', 'beq op3_u',
        'movs r0,#0x53', 'ldrh r1,[r4,#10]', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        'movs r0,#0x62', 'ldrh r1,[r4,#10]', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        'b op3_u',
        'op3_nosync_cfg:',
        'ldrh r2,[r4,#10]', 'cmp r2,#0', 'beq op3_u',
        'movs r0,#0x7f', 'movs r1,#6', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        'movs r0,#0x53', 'ldrh r1,[r4,#10]', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        'movs r0,#0x62', 'ldrh r1,[r4,#10]', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        'op3_u:',
        'ldrb r1,[r4,#5]', 'tst r1,#8', 'bne op3_sync',
        'movs r0,#0x7f', 'movs r1,#7', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        'movs r0,#0x40', 'movs r1,#0x41', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        'movs r0,#0x42', 'ldrh r1,[r4,#8]', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        'movs r0,#0x40', 'movs r1,#0x40', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        'b switch_bank',
        'op3_sync:',
        # Public order: 07:40=0x40, 07:42=U(0x19), then one 0->1->0 pulse.
        'movs r0,#0x7f', 'movs r1,#7', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        'movs r0,#0x40', 'movs r1,#0x40', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        # W233 order: the sync table writes 07:42=0x19 first, then legacy
        # cfg_apply overwrites it with arg0. For plain --sync keep a single
        # write so U sweeps do not add a write that is not part of the test.
        'ldrb r1,[r4,#5]', 'tst r1,#0x10', 'beq op3_sync_u',
        'movs r0,#0x42', 'movs r1,#0x19', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        'op3_sync_u:',
        'movs r0,#0x42', 'ldrh r1,[r4,#8]', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        'movs r0,#0x40', 'movs r1,#0x41', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        'movs r0,#0x40', 'movs r1,#0x40', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        'b switch_bank',
        'do_op1:',
        'ldrb r1,[r4,#5]', 'tst r1,#8', 'beq op1_nosync',
        f'bl #{sync_fast:#x}', 'cmp r0,#0', 'bne s_fail',
        'op1_nosync:',
        'movs r0,#0x7f', 'movs r1,#7', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        'movs r0,#0x40', 'movs r1,#0x41', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        # Hold origin = the 07:40=0x41 landing, so t_release is the true hold length.
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'str r0,[r4,#12]',
        'switch_bank:',
        # Always issue the bank select: op 1/3 leave the sensor in Bank 7 above,
        # and a prior command whose final 7F=0 write timed out may also leave it elsewhere.
        'ldrb r1,[r4,#1]', 'movs r0,#0x7f', f'bl #{wr:#x}', 'cmp r0,#0', 'beq s_fail',
        'bank_ready:',
        'movs r0,#0', 'pop {pc}',
        's_fail:', 'movs r0,#4', 'pop {pc}', '.ltorg',
    ]))
    pack = b.code('p234_pack', _w([
        'push {lr}', 'mov r4,r0',
        'ldrb r0,[r4,#0]', 'cmp r0,#1', 'bne rel_done',
        'ldrb r0,[r4,#6]', 'cmp r0,#0', 'bne rel_done',
        'movs r0,#0x7f', 'movs r1,#7', f'bl #{wr:#x}',
        'movs r0,#0x40', 'movs r1,#0x40', f'bl #{wr:#x}',
        'rel_done:',
        # Bank 0 is mandatory before any stock replay; on failure skip it (status 5).
        f'bl #{bank0:#x}', 'cmp r0,#0', 'bne b0_ok',
        'movs r0,#5', 'strb r0,[r4,#20]',
        'b post_17_done',
        'b0_ok:',
        'movs r0,#0x17', f'bl #{rd:#x}', 'cmp r1,#0', 'it eq', 'strbeq r0,[r4,#29]',
        'post_17_done:',
        'ldrb r0,[r4,#20]', 'ldrb r1,[r4,#21]', 'orr r0,r0,r1,lsl #8',
        'ldrb r1,[r4,#22]', 'orr r0,r0,r1,lsl #16',
        'ldrb r1,[r4,#7]', 'orr r0,r0,r1,lsl #24', 'str r0,[r6,#0x38]',
        'ldrb r0,[r4,#24]', 'ldrb r1,[r4,#25]', 'orr r0,r0,r1,lsl #8',
        'ldrb r1,[r4,#26]', 'orr r0,r0,r1,lsl #16',
        'ldrb r1,[r4,#27]', 'orr r0,r0,r1,lsl #24', 'str r0,[r6,#0x3c]',
        'ldrh r0,[r4,#30]', 'ldrb r1,[r4,#29]', 'orr r0,r0,r1,lsl #16',
        'ldrb r1,[r4,#0]', 'orr r0,r0,r1,lsl #24', 'str r0,[r6,#0x40]',
        'ldrh r0,[r4,#16]', 'ldrh r1,[r4,#18]', 'orr r0,r0,r1,lsl #16', 'str r0,[r6,#0x44]',
        'movs r0,#0',
        'ldrb r1,[r4,#5]', 'tst r1,#4', 'it ne', 'movne r0,#1',
        'ldrb r1,[r4,#20]', 'cmp r1,#4', 'it eq', 'moveq r0,#1',
        'cmp r1,#5', 'it eq', 'moveq r0,#0',
        f'bl #{finish:#x}', 'pop {pc}',
        '.ltorg',
    ]))
    run_op = b.code('p234_run_op', _w([
        'push {lr}', 'mov r4,r0',
        'ldrb r0,[r4,#0]',
        'cmp r0,#8', 'bne not_op8',
        'mov r0,r4', f'bl #{gate:#x}',
        'pop {pc}',
        'not_op8:',
        'cmp r0,#9', 'bne not_op9',
        'mov r0,r4', f'bl #{pause_read:#x}',
        'pop {pc}',
        'not_op9:',
        'cmp r0,#10', 'bne not_op10',
        'mov r0,r4', f'bl #{cycle_read:#x}',
        'pop {pc}',
        'not_op10:',
        'cmp r0,#4', 'bne not_op4',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'str r0,[r4,#12]',
        'mov r0,r4', f'bl #{sweep:#x}',
        'pop {pc}',
        'not_op4:',
        'cmp r0,#5', 'bne not_op5',
        'mov r0,r4', f'bl #{op5:#x}',
        'pop {pc}',
        'not_op5:',
        'cmp r0,#6', 'bne not_op6',
        'mov r0,r4', f'bl #{op6:#x}',
        'pop {pc}',
        'not_op6:',
        'cmp r0,#7', 'bne not_op7',
        'mov r0,r4', f'bl #{op7:#x}',
        'cmp r0,#0', 'bne run_op_ret',
        'mov r0,r4', f'bl #{loop:#x}',
        'pop {pc}',
        'not_op7:',
        'cmp r0,#2', 'bne run_loop',
        'mov r0,r4', f'bl #{pulse:#x}',
        'cmp r0,#0', 'bne run_op_ret',
        'run_loop:',
        'mov r0,r4', f'bl #{loop:#x}',
        'run_op_ret:', 'pop {pc}', '.ltorg',
    ]))
    return b.code('p234_probe', _w([
        'push {r4-r11,lr}',
        'ldrb r0,[r4,#2]', 'cmp r0,#0', 'bne bad_ret',
        f'ldr r6,={HW:#x}',
        'ldrb r0,[r4,#14]', 'cmp r0,#10', 'bhi bad_ret',
        'ldrb r1,[r4,#15]', 'cmp r1,#31', 'bhi bad_ret',
        'ldrb r2,[r4,#16]', 'cmp r2,#0x7e', 'bhi bad_ret',
        'ldrb r3,[r4,#19]',
        'cmp r1,#0', 'beq bank_ok',
        'tst r3,#1', 'beq bad_ret',
        'bank_ok:',
        'ldrh r12,[r4,#20]', 'ldrh r1,[r4,#22]',
        'cmp r0,#3', 'bne chk_op4',
        'cmp r12,#16', 'blo bad_ret',
        'cmp r12,#120', 'bhi bad_ret',
        'cmp r1,#5', 'bhi bad_ret',
        'orr r3,r3,#4',
        'b params_ok',
        'chk_op4:',
        'cmp r0,#4', 'bne chk_op7',
        'cmp r12,#0', 'it eq', 'moveq r12,#16',
        'cmp r12,#32', 'it hi', 'movhi r12,#32',
        'b params_ok',
        'chk_op7:',
        'cmp r0,#7', 'bne chk_op8',
        'cmp r1,#16', 'blo bad_ret',
        'cmp r1,#120', 'bhi bad_ret',
        'movw r5,#2000', 'cmp r12,r5', 'it hi', 'movhi r12,r5',
        'orr r3,r3,#4',
        'b params_ok',
        'chk_op8:',
        'cmp r0,#8', 'bne chk_other',
        # op8 is a Bank-7 gate-train only; 120..1000 us per cycle, 1..16 cycles.
        'ldrb r5,[r4,#15]', 'cmp r5,#7', 'bne bad_ret',
        'cmp r12,#120', 'blo bad_ret',
        'movw r5,#1000', 'cmp r12,r5', 'it hi', 'movhi r12,r5',
        'cmp r1,#1', 'blo bad_ret',
        'cmp r1,#16', 'bhi bad_ret',
        'orr r3,r3,#4',
        'b params_ok',
        'chk_other:',
        'movw r5,#2000', 'cmp r12,r5', 'it hi', 'movhi r12,r5',
        'movw r5,#500', 'cmp r1,r5', 'it hi', 'movhi r1,r5',
        'params_ok:',
        # Ops 1/2/3/7 write 07:40 or frame-period registers: always replay the
        # stock recipe afterwards so the sensor never keeps a lab configuration.
        'cmp r0,#1', 'beq force_replay',
        'cmp r0,#2', 'beq force_replay',
        'cmp r0,#8', 'beq force_replay',
        'cmp r0,#9', 'beq force_replay',
        'b replay_done',
        'force_replay:', 'orr r3,r3,#4',
        'replay_done:',
        'sub sp,#32', 'movs r5,#0',
        'str r5,[sp,#12]', 'str r5,[sp,#16]', 'str r5,[sp,#20]',
        'str r5,[sp,#24]', 'str r5,[sp,#28]',
        'strb r0,[sp,#0]', 'strh r1,[sp,#10]',
        'ldrb r1,[r4,#15]', 'strb r1,[sp,#1]',
        'strb r2,[sp,#2]',
        'ldrb r1,[r4,#17]', 'cmp r1,#0', 'bne s_nz',
        'cmp r0,#4', 'ite eq', 'moveq r1,#24', 'movne r1,#128',
        's_nz:', 'strb r1,[sp,#3]',
        'ldrb r1,[r4,#18]', 'strb r1,[sp,#4]',
        'strb r3,[sp,#5]', 'strh r12,[sp,#8]',
        'movs r1,#1', 'strb r1,[sp,#20]',
        'movs r1,#255', 'strb r1,[sp,#26]',
        'add r1,r6,#0x38', 'movs r2,#48',
        'z_hw:', 'subs r2,#4', 'str r5,[r1,r2]', 'bne z_hw',
        f'bl #{claim:#x}', 'cmp r0,#0', 'beq early_fail',
        'mov r0,sp', f'bl #{setup:#x}', 'cmp r0,#0', 'bne spi_fail',
        'mov r0,sp', f'bl #{run_op:#x}',
        'cmp r0,#0', 'beq loop_done',
        'strb r0,[sp,#20]', 'b cleanup',
        'loop_done:',
        f'ldr r0,={GRTC:#x}', 'ldr r0,[r0]', 'ldr r1,[sp,#12]', 'subs r0,r0,r1',
        'movw r1,#0xffff', 'cmp r0,r1', 'it hi', 'movhi r0,r1',
        'strh r0,[sp,#30]',
        'b cleanup',
        'spi_fail:',
        'movs r0,#4', 'strb r0,[sp,#20]',
        'cleanup:',
        'mov r0,sp', f'bl #{pack:#x}',
        'add sp,#32',
        'cmp r0,#1', 'bne bad_ret',
        'movs r0,#1', 'pop {r4-r11,pc}',
        'early_fail:', 'add sp,#32',
        'bad_ret:', 'movs r0,#0', 'pop {r4-r11,pc}', '.ltorg',
    ]))


def _install_dispatcher(b, probe, reinit, stock_handler):
    dispatch = b.code('p234_dispatch', [
        'push.w {r0-r7,r12,lr}',
        f'ldr r4,={PACKET:#x}',
        'ldr r0,[r4,#4]', 'bic r0,r0,#0x8000', 'ldr r1,=0x7a001601', 'cmp r0,r1', 'bne pass',
        'ldrh r0,[r4,#2]', 'cmp.w r0,#0x800', 'bne pass',   # target=0, length=8 only
        'ldr r0,[r4,#8]', 'cmp r0,#0', 'beq fail',
        'ldrb r5,[r4,#5]',
        'ldrh r7,[r4,#12]',
        'movw r1,#0x7f54', 'cmp r7,r1', 'beq chk_get4',
        'movw r1,#0x7f58', 'cmp r7,r1', 'beq chk_get8',
        'cmp r5,#0x16', 'bne pass',
        'movw r1,#0x7f5b', 'cmp r7,r1', 'beq do_probe',
        'movw r1,#0x7f5f', 'cmp r7,r1', 'beq do_reinit',
        'pass:', 'pop.w {r0-r7,r12,lr}', f'b.w #{stock_handler:#x}',
        'chk_get4:', 'cmp r5,#0x96', 'bne pass',
        f'ldr r6,={HW+0x38:#x}', 'add r1,r4,#16', 'movs r2,#12',
        'cp4:', 'ldr r0,[r6],#4', 'str r0,[r1],#4', 'subs r2,#1', 'bne cp4',
        'b ok_get',
        'chk_get8:', 'cmp r5,#0x96', 'bne pass',
        f'ldr r6,={HW:#x}', 'ldrb r0,[r6,#0x38]', 'ldrb r1,[r6,#0x43]',
        'orr r0,r0,r1,lsl #8', 'str r0,[r4,#16]',
        'movs r0,#0', 'str r0,[r4,#20]', f'movw r0,#{SCHEMA}', 'str r0,[r4,#24]',
        'ok_get:', f'movw r0,#{SCHEMA}', 'strh r0,[r4,#14]',
        'movs r0,#58', 'movs r1,#160', 'b reply',
        'do_probe:', f'bl #{probe:#x}', 'cmp r0,#0', 'beq fail', 'b ok_ctrl',
        'do_reinit:', f'bl #{reinit:#x}', 'cmp r0,#0', 'beq fail',
        'ok_ctrl:', f'movw r0,#{SCHEMA}', 'strh r0,[r4,#14]',
        'movs r0,#10', 'movs r1,#160', 'b reply',
        'fail:', 'movs r0,#0', 'movs r1,#163',
        'reply:', 'strb r0,[r4,#3]', 'strb r1,[r4]',
        'pop.w {r0-r7,r12,pc}', '.ltorg',
    ])
    b.branch(M.GROUP1, dispatch, 'W234 stationary frame-register lab dispatcher')
    return dispatch


def build():
    b = target214.mouse_builder()
    _pack_recipes(b)
    assert b.image.get(M.GROUP1, 8) == bytes.fromhex('2de9f041ac4c6379')
    stock_handler = b.code('stock_fallback', ['push.w {r4,r5,r6,r7,r8,lr}', f'b.w #{M.GROUP1+4:#x}', '.ltorg'])
    delay, xfer, wr, rd, burst, reset, bank0 = _build_helpers(b)
    claim, finish = _build_claim_and_cleanup(b, delay, wr, rd, reset)
    reinit = _build_reinit(b, bank0, claim, finish)
    sweep = _build_sweep(b, delay, wr, rd)
    op5, op6, op7 = _build_burst_ops(b, delay, wr, burst)
    sync_common, sync_fast = _build_sync_helpers(b, wr, rd)
    train_cfg = _build_train_cfg(b, wr, sync_common)
    gate = _build_gate_train(b, wr, rd, train_cfg)
    pause_read = _build_pause_read(b, delay, wr, rd, burst, train_cfg)
    cycle_read = _build_cycle_read(b, delay, wr, rd, burst, train_cfg)
    probe = _build_probe(b, delay, wr, rd, claim, finish, sweep, bank0, op5, op6, op7,
                         sync_common, sync_fast, train_cfg, gate, pause_read, cycle_read)
    _install_dispatcher(b, probe, reinit, stock_handler)
    return b, patched_image(b)


if __name__ == '__main__':
    b, im = build()
    out = LAB / 'W234g.hex'
    b.write(out)
    import hashlib
    print('W234g.hex sha256:', hashlib.sha256(out.read_bytes()).hexdigest())
    print('remaining free bytes:', sum(e - a for a, e in b.pools), 'pools:', len([1 for a, e in b.pools if e > a]))
