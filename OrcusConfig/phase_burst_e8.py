"""E8 joint wired GPIO and SPI launch-counter observation. No phase writes."""
import struct
from functools import partial
import phase_burst_e7 as e7
from phase_burst_e7 import base, MAX_EVENTS, REPLY_LENGTH, DATA_EVENT_BASE, DATA_COUNT_OFFSET

MAGIC = 0xDE
SCHEMA = 8
CAPTURE = 500
RELEASE = 'ZERO-MOTION-OBS-E8'


def source(record):
    # Initial sentinel forces a baseline sample. Include the 8-bit counter
    # above bit 15 so STRH in the shared append helper discards it.
    ops = e7._source(record)
    i = ops.index('mov r8,r2') + 1
    ops[i:ops.index('loop:')] = ['mov.w r9,#-1']
    ops.insert(ops.index('cmp r10,r9'), 'orr.w r10,r10,r3,lsl #16')
    ops[ops.index('cmp r1,#221')] = f'cmp r1,#{MAGIC}'
    ops[ops.index('cmp r11,#1000')] = f'cmp r11,#{CAPTURE}'
    ops[ops.index('movs r0,#7')] = f'movs r0,#{SCHEMA}'
    ops = ops[:ops.index('reject:')]
    return [op.replace('reject', 'fail') for op in ops]


def packet(nonce):
    return base.packet(nonce=nonce, magic=MAGIC)


def parse_payload(data, nonce):
    expected = bytes([0, base.OP]) + struct.pack('<IHH', nonce, MAGIC, SCHEMA)
    if not nonce or len(data) != REPLY_LENGTH or data[:10] != expected:
        raise ValueError('wrong E8 envelope')
    n = data[DATA_COUNT_OFFSET]
    if not 1 <= n <= MAX_EVENTS:
        raise ValueError('missing baseline or invalid E8 count')
    events, waits = [], []
    pending = None
    ambiguous = missed = 0
    for i in range(n):
        raw, spi = struct.unpack_from('<HB', data, DATA_EVENT_BASE + 3*i)
        t, level = raw & 0x7fff, raw >> 15
        if t >= CAPTURE or (events and t <= events[-1]['elapsed_ticks']):
            raise ValueError('unresolved E8 clock')
        kind = 'baseline'
        if events:
            last = events[-1]
            edge = last['level'] != level
            delta = (spi - last['spi_low']) & 255
            if not edge and not delta:
                raise ValueError('duplicate state')
            if delta:
                missed += delta - 1
                ambiguous += int(edge)
                kind = 'both' if edge else 'counter'
                if pending is not None and delta == 1 and not edge:
                    waits.append(t - pending)
                pending = None
            else:
                kind = 'rise' if level else 'fall'
                pending = None if level else t
        events.append(dict(elapsed_ticks=t, level=level, spi_low=spi, kind=kind))
    return dict(valid=True, events=events, event_count=n,
                time_complete=n < MAX_EVENTS, event_overflow=n == MAX_EVENTS,
                ambiguous_changes=ambiguous, missed_increments=missed,
                fall_to_counter_ticks=waits, frame_clock_verified=False)


def build_verified():
    if not __debug__:
        raise RuntimeError('assertions required')
    saved = base.MAGIC, base.RELEASE, base.verify_experiment, base.experiment
    try:
        base.MAGIC, base.RELEASE = MAGIC, RELEASE
        base.verify_experiment = partial(e7.verify, joint=True)
        base.experiment = partial(e7.experiment, sample_source=source)
        return base.build_verified()
    finally:
        base.MAGIC, base.RELEASE, base.verify_experiment, base.experiment = saved
