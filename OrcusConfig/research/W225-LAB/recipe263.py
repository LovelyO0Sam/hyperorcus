"""W263: one motion read and up to three complete bank-7 marker pairs.

Counts are TIMER131 ticks (16 MHz). The SPI address and dummy byte
are inseparable. Never publish a bare dummy or wait for a past compare.
"""
import recipe252
from pair import assemble

EARLY, WRITE, MIDDLE = 448, 808, 952
ACQUIRE, TARGET = 1536, 1696
MARGIN = 48
# Signed prediction is limited to -4..3 offsets, 32 ticks each.
assert min(WRITE-EARLY-224, MIDDLE-WRITE,
           min(ACQUIRE,TARGET-3*32)-224-MIDDLE-224,
           1991+32-(TARGET+4*32)) >= 57+16+MARGIN


def guard(b, route, elastic=None, hardened=False):
    # r1 holds SPIM for hw_advance. r7-r11 belong to interrupted code.
    # The caller immediately selects CS for the next motion transaction.
    # A late dummy still owns CS, so first terminate the abandoned read.
    miss = b.code('abort263', [
        *(['lsls r2,r3,#16','str r2,[r4,#40]','movs r3,#0'] if elastic else
          ['movs r3,#0', 'str r3,[r4,#40]']),
        'strb r3,[r4,#80]',  # next poll must reissue U, even if unchanged
        'ldrh r0,[r4,#82]', 'adds r0,#1', 'strh r0,[r4,#82]', 'bx lr'])
    miss_tail = miss + len(assemble(['lsls r2,r3,#16', 'str r2,[r4,#40]'], 0))
    retry=elastic(b,miss) if elastic else 0
    if hardened:
        # W265 hard guard. The capture task completes in the 16 MHz timer
        # domain, so a CC5 read issued a few CPU cycles after the task
        # write can still return the 1616 sentinel the previous phase-0
        # service left there. A stale sentinel read as "now" puts every
        # auxiliary compare (400..1628) in the past, so W256-W263 skipped
        # every auxiliary launch on hardware (field: valid markers 0.0%)
        # while the offline harness captured synchronously and never saw
        # it. Read the target compare first - it doubles as settling
        # time - then dsb, then read the capture. A capture that still
        # has not landed reads the sentinel: 1616+MARGIN exceeds every
        # auxiliary compare, so the existing late path takes the bounded
        # miss (reissue U, count the skip at HW+82) with no extra code.
        # Layout stays inside the W264 86-byte slot: +2 for the shift and
        # +2 for the dsb, funded by dropping the separate re-read.
        ops = [
            'cbz r3,ok', 'cmp r3,#3', 'bhi ok',
            'ldr r5,=0x5f9a3000', 'movs r0,#1', 'str r0,[r5,#84]', 'dsb sy',
            f'ldr r2,={route:#x}', 'ldrb r2,[r2,r3]',
            # CC5 is read while r5 is still the bare TIMER base. The dsb
            # plus the route literal chain give the 16 MHz capture task
            # its settling time; the route byte itself is a BYTE offset
            # into the compare window (0x1c0+route / 0x540+route), never
            # a channel number, so it shifts r5 without a scale.
            'ldr r0,[r5,#0x554]',
            'add r5,r2',
            'ldr r2,[r5,#0x540]',
            f'adds r0,#{MARGIN}',
            'cmp r0,r2', 'bls ok',
            'ldrb r2,[r4,#126]', 'cmp r2,#128', 'bhs abort',
            # Never start a late classic pause. A release must still run
            # even when the pause END arrived after its planned compare.
            # (bne form saves 2 bytes over mov.w+it; the movs flags are dead.)
            'cmp r3,#3', 'beq release', 'cmp r3,#1', 'bne keep3',
            'movs r3,#0', 'strb r3,[r4,#80]', 'keep3:', 'bx lr',
            'release:', 'cmp r0,#1856', 'it ls', 'strls r0,[r5,#0x540]', 'bx lr',
            'abort:', *( [f'b.w #{retry:#x}'] if retry else
                ['ldr r0,=0x5f938004', 'movs r2,#128', 'str r2,[r0]',
                 'movs r0,#0', 'str r0,[r4,#64]', f'b #{miss:#x}']),
            'ok:', 'bx lr', '.ltorg']
        return b.code('deadline256', ops)
    return b.code('deadline256', [
        'cbz r3,ok', 'cmp r3,#3', 'bhi ok',
        'ldr r5,=0x5f9a3000', 'movs r0,#1', 'str r0,[r5,#84]',
        f'ldr r2,={route:#x}', 'ldrb r2,[r2,r3]', 'ldr r0,[r5,#0x554]',
        f'adds r0,#{MARGIN}', 'add r5,r2', 'ldr r2,[r5,#0x540]',
        'cmp r0,r2', 'bls ok',
        'ldrb r2,[r4,#126]', 'cmp r2,#128', 'bhs abort',
        # Never start a late classic pause. A release must still run
        # even when the pause END arrived after its planned compare.
        'cmp r3,#3', 'beq release', 'cmp r3,#1', 'mov.w r3,#0',
        'it eq', 'strbeq r3,[r4,#80]', 'bx lr',
        'release:', 'cmp r0,#1856', 'it ls', 'strls r0,[r5,#0x540]', 'bx lr',
        'abort:', *( [f'b.w #{retry:#x}'] if retry else
            ['ldr r0,=0x5f938004', 'movs r2,#128', 'str r2,[r0]',
             'movs r0,#0', 'str r0,[r4,#64]', f'b #{miss:#x}']),
        'ok:', 'bx lr', '.ltorg'])

# Classic pulses have two independent two-byte writes. The old pause
# at 216 was only 47 ticks after a nominal motion END at 169.
AFTER_READ = recipe252.AFTER_READ.copy()
AFTER_READ[AFTER_READ.index('movs r2,#216')] = 'movw r2,#448'
AFTER_READ[AFTER_READ.index('addw r0,r0,#304')] = 'addw r0,r0,#576'
