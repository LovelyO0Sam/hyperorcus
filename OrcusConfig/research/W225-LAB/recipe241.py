"""W241: apply the W233/W234C-verified sensor sync configuration at R1 arm.

The table is the one live-tested in W234C (--sync, real hardware, 2026-12-30):
0D:48=FC disables the built-in MotionSync, 06:53=03 / 06:62=03 / 06:6D=8F /
06:6E=70 switch the sensor into the continuous-frame configuration (median
frame period 105 -> 50 us measured on hardware), and 07:40=40 restores the
release state so every later beat reads a fresh frame. With frames updating
roughly twice as fast, the five-phase 8 kHz reads no longer hit repeat frames
during micro-pauses (the W237 43 s wireless window showed 5% misses in runs
averaging ~6 beats), so the host report stream stops starving.

Every transfer is checked through blx r6 (stock WR|1, live in the
hw_sync_enter prologue); a failed pair aborts the arm with first_failed
(0x12) before legacy_apply touches anything. The table ends in bank 7 so
legacy_apply and the five-phase reads stay in the exclusive bank. 07:42 is
NOT written here: the W240 controller keeps trimming U through its own
register path, and the stock value already matches the public sync design.
"""


def install(b):
    tab = b.alloc('hw241_tab_sync', bytes([
        0x7f, 0x0d, 0x48, 0xfc,
        0x7f, 6, 0x53, 3, 0x62, 3, 0x6d, 0x8f, 0x6e, 0x70,
        0x7f, 7, 0x40, 0x40, 0xff]), 1)
    fn = b.code('hw241_sync', [
        'push {r4,lr}', f'ldr r4,={tab:#x}',
        'loop:', 'ldrb r0,[r4],#1', 'cmp r0,#0xff', 'beq ok',
        'ldrb r1,[r4],#1', 'blx r6', 'cbz r0,fail', 'b loop',
        'ok:', 'movs r0,#1', 'pop {r4,pc}',
        'fail:', 'movs r0,#0', 'pop {r4,pc}', '.ltorg'])
    return fn
