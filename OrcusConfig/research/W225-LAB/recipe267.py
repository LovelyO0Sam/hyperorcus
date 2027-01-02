"""W267: reliable 8 kHz motion delivery plus plant-delay-safe frame phase lock.

Field data from W266 (4 kHz effective host rate, large gaps, merged deltas)
points at three independent mechanisms:

1. enqueue266 rejected a second queued sample unless RX byte1 bit7 was set.
   Any delayed TIMER130 decode while depth==1 discarded a valid on-surface
   sample, producing alternate missing reports and doubled motion deltas.
   Accept every non-lift sample into the spare slot and always pend IRQ418.
2. edge264 stepped U by up to +/-4 per tick while the PAW3955 07:42 write
   needs ~1.5 frames to take effect (W234 measured 1.361 us/tick, L~1.5T).
   Frequent large U writes also produced 9% double-period frame gaps in the
   W234 write-window experiment. Cap the step to +/-1 (or +/-2 on a sustained
   streak) and rate-limit 07:42 writes to at most one every two polls.
3. The cross-domain CC5 capture in deadline256 was polled only four times;
   a slower peripheral landing caused a false sentinel and aborted the whole
   probe sequence. Poll up to eight times within the existing code slot.
"""
import recipe264, recipe266

share_tails = recipe266.share_tails
consumer = recipe266.consumer


def producer(b):
    # IRQ421 only. HW+0x68 = depth, 0x58 = oldest, 0x80 = spare.
    # RX byte2 = 0xB7 signature (checked before entry), byte1 bit3 = lift.
    # Never drop a valid on-surface sample just because byte1 bit7 is clear:
    # that bit marks motion on the sensor status byte and is frequently zero
    # on stationary or slow frames, which previously lost the entire poll.
    return b.code('enqueue267', [
        'cmp r6,#2', 'bhs done', 'ldrd r0,r1,[r5]',
        'cbz r6,first', 'tst r0,#0x800', 'bne done',
        'strd r0,r1,[r4,#128]', 'b pend',
        'first:', 'strd r0,r1,[r4,#88]',
        'uxtb r0,r0', 'movw r2,#0x707', 'orr r0,r2,r0,lsl #16', 'str r0,[r4,#12]',
        'pend:', 'adds r6,#1', 'strb r6,[r4,#104]',
        'ldr r2,=0xe000e234', 'movs r0,#4', 'str r0,[r2]',
        'done:', 'bx lr', '.ltorg'])


def guard(b, route):
    return recipe266.guard(b, route, polls=8)


def install(b):
    # W266 vote/streak controller retained; 07:42 write frequency is halved
    # by the parity gate in NEXT to avoid frequent-write frame stalls.
    return recipe264.install(b)


# Rate-limit 07:42 writes to at most one every two polls: frequent U writes
# caused 9% double-period frame stalls in the W234 write-window experiment.
# HW+123 (pending U difference) stays intact until the next even poll writes it.
NEXT = recipe264.NEXT.copy()
i = NEXT.index('ldrb r0,[r4,#123]')
assert NEXT[i:i + 3] == ['ldrb r0,[r4,#123]', 'cbz r0,no_write', 'movs r3,#1']
NEXT[i:i + 3] = [
    'ldrb r0,[r4,#123]', 'cbz r0,no_write',
    'ldrb r2,[r4,#4]', 'lsls r2,#31', 'bne no_write', 'movs r3,#1']
