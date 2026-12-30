"""E7: bounded P0.08 transition log with the wired SPI launch counter.

Only the private diagnostic GET is added.  The capture runs for at most one
millisecond in the existing report thread, records at most fourteen P0.08
transitions, and never writes a peripheral register or sensor register.
"""
import struct
from contextlib import contextmanager

import phase_obs_firmware as base

MAGIC = 0xDD
SCHEMA = 7
REPLY_LENGTH = 58
RELEASE = 'ZERO-MOTION-OBS-E7'
CAPTURE_US = 1000
MAX_EVENTS = 14
EVENT_BASE = 16                 # packet bytes 16..57: 14 x 3-byte events
COUNT_OFFSET = 58
# The HID reply begins at packet byte 6; parse_payload receives that slice.
DATA_EVENT_BASE = EVENT_BASE - 6
DATA_COUNT_OFFSET = COUNT_OFFSET - 6

# r4=packet.  The other callee-saved registers used by the loop are restored
# by the final wide pop.  At entry r7 points at the ZERO state; it is moved to
# r12 before loading the two diagnostic peripheral bases.
SAMPLE = [
    'push.w {r4-r11,lr}',
    'cmp r0,#8', 'bne reject', 'ldrb r1,[r4,#2]', 'cbnz r1,reject',
    'ldr r1,[r4,#8]', 'cbz r1,reject', 'ldrh r1,[r4,#12]',
    f'cmp r1,#{MAGIC}', 'bne reject',
    f'ldr r1,={base.TRANSPORT:#x}', 'ldrb r1,[r1]', 'cmp r1,#0', 'bne fail',
    'mov r12,r7',
    f'ldr r6,={base.GPIO:#x}', f'ldr r7,={base.GRTC:#x}',
    'ldr r0,[r6,#0xa0]', 'lsls r0,r0,#30', 'bne fail',
    'add.w r5,r4,#16', 'movs r0,#0', f'strb r0,[r4,#{COUNT_OFFSET}]',
    # Capture origin.  The flag field must be clear before trusting it.
    'ldrd r2,r3,[r7]', 'lsrs r3,r3,#30', 'bne fail', 'mov r8,r2',
    'ldr r0,[r6,#12]', 'ubfx r9,r0,#8,#1',
    'loop:',
    'ldrd r2,r3,[r7]', 'lsrs r3,r3,#30', 'bne fail', 'subs.w r11,r2,r8',
    'bcc fail', f'cmp r11,#{CAPTURE_US}', 'bhs finish',
    'ldr r0,[r6,#12]', 'ubfx r10,r0,#8,#1',
    'ldrb.w r3,[r12,#138]', 'cmp r10,r9', 'beq loop',
    'bl __RECORD__', 'mov r9,r10',
    f'cmp r0,#{MAX_EVENTS}', 'bhs finish',
    'b loop',
    'finish:',
    f'movs r0,#{SCHEMA}', 'strh r0,[r4,#14]',
    f'movs r0,#{REPLY_LENGTH}', 'pop.w {r4-r11,pc}',
    'fail:', 'movs r0,#0', 'pop.w {r4-r11,pc}',
    'reject:', 'movs r0,#0', 'pop.w {r4-r11,pc}',
]

# Event append is a separate proven-pool helper.  r11=elapsed, r10=new level,
# r3=SPI counter low byte, r5=next event, r4=packet.  Returning the new count
# in r0 lets the caller enforce the fourteen-event bound.
RECORD = [
    'orr.w r0,r11,r10,lsl #15', 'strh r0,[r5]', 'strb r3,[r5,#2]', 'adds r5,#3',
    f'ldrb r0,[r4,#{COUNT_OFFSET}]', 'adds r0,#1', f'strb r0,[r4,#{COUNT_OFFSET}]',
    'bx lr',
]


def _source(record):
    return [f'bl #{record:#x}' if line == 'bl __RECORD__' else line
            for line in SAMPLE]


@contextmanager
def experiment(common, fixed_entry=None, *, sample_source=_source):
    """Install E7 in proven recipe pools with no new flash region.

    The event append helper occupies the freed 24-byte pool.  Request
    validation and the wired-transport guard are folded into the capture
    entry, and the final gate is only a four-byte branch.
    """
    from ORCUS import mouse

    Builder = common.Builder
    original = Builder.code
    install = mouse.install
    info = {}

    def code(b, name, source):
        if name != 'orcus_group1':
            return original(b, name, source)
        if 'handler' in info:
            raise ValueError('duplicate experiment handler')
        handler = original(b, name, base.insert(source, fixed_entry))
        info['handler'] = handler
        return handler

    def defer(b):
        install(b)
        from phase_literal_pool_candidate import free
        info['before_helpers'] = free(b)
        order = {end: i for i, (_, end) in enumerate(b.pools)}
        b.pools.sort(key=lambda p: (p[1] - p[0], p[0]))
        try:
            record = original(b, 'observe_e7_record', RECORD)
            sample = original(b, 'observe_e1_sample', sample_source(record))
            entry = original(b, 'observe_e1_gate', [f'b.w #{sample:#x}'])
        except Exception as e:
            raise ValueError(f'E7 allocation failed; available pools {info["before_helpers"]}') from e
        finally:
            b.pools.sort(key=lambda p: order[p[1]])
        info.update(record=record, sample=sample, entry=entry)
        if fixed_entry is not None and fixed_entry != entry:
            raise ValueError('E7 planning target did not reproduce after linking')

    Builder.code = code
    mouse.install = defer
    try:
        yield info
    finally:
        Builder.code = original
        mouse.install = install


def packet(nonce):
    return base.packet(nonce=nonce, magic=MAGIC)


def parse_payload(data, nonce):
    if not nonce or data[:8] != bytes([0, base.OP]) + struct.pack('<IH', nonce, MAGIC):
        raise ValueError('wrong E7 envelope')
    if len(data) != REPLY_LENGTH or data[8:10] != b'\x07\x00':
        raise ValueError('wrong E7 length/schema')
    n = data[DATA_COUNT_OFFSET]
    overflow = n == MAX_EVENTS
    if n > MAX_EVENTS:
        raise ValueError('invalid E7 count')
    events = []
    previous_level = None
    previous_elapsed = -1
    for i in range(n):
        off = DATA_EVENT_BASE + i * 3
        raw = int.from_bytes(data[off:off + 2], 'little')
        elapsed, level, spi = raw & 0x7FFF, raw >> 15, data[off + 2]
        if elapsed <= 0 or elapsed >= CAPTURE_US or elapsed <= previous_elapsed:
            raise ValueError('E7 event time is not strictly increasing or not elapsed time')
        if level not in (0, 1) or (previous_level is not None and level == previous_level):
            raise ValueError('E7 transitions must alternate levels')
        events.append(dict(elapsed_ticks=elapsed, level=level, spi_low=spi))
        previous_level, previous_elapsed = level, elapsed
    return dict(valid=True, events=events, event_count=n,
                time_complete=not overflow, event_overflow=overflow,
                frame_clock_verified=False)


def verify(im, info, *, joint=False):
    """Execute the actual patched handler; external inputs are explicitly stubbed."""
    from ORCUS import mouse as M, sensor
    from superlamzu.emulation import Arm
    from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
    from unicorn.arm_const import UC_ARM_REG_BASEPRI, UC_ARM_REG_PRIMASK

    if joint:
        from phase_burst_e8 import packet, parse_payload, MAGIC
    else:
        from phase_burst_e7 import packet, parse_payload, MAGIC
    reads, writes, depths = [], [], []
    clock_pairs, clock_i = [], [0]
    levels, level_i = [], [0]
    spi_counts, spi_i = [], [0]
    io_writes = []
    with Arm(im, layout=sensor.LAYOUT) as a:
        for addr in (base.GPIO, base.GRTC & ~4095):
            a.uc.mem_map(addr, 4096)

        def read(u, access, p, z, v, d):
            reads.append((p, z))
            if p == base.GRTC:
                tick, flags = clock_pairs[clock_i[0]]
                u.mem_write(p, struct.pack('<II', tick & 0xFFFFFFFF, flags))
                clock_i[0] += 1
            elif p == base.GPIO + 12:
                level = levels[level_i[0]]
                level_i[0] += 1
                u.mem_write(p, struct.pack('<I', 0xFFFFFEFF | (level << 8)))
        a.add_hook(UC_HOOK_MEM_READ, read, begin=0x40000000, end=0x5FFFFFFF)

        def state_read(u, access, p, z, v, d):
            reads.append((p, z))
            u.mem_write(p, bytes([spi_counts[spi_i[0]] & 255]))
            spi_i[0] += 1
        a.add_hook(UC_HOOK_MEM_READ, state_read, begin=M.STATE + 138, end=M.STATE + 138)
        a.add_hook(UC_HOOK_MEM_WRITE,
                   lambda u, x, p, z, v, d: io_writes.append((p, z, v)),
                   begin=0x40000000, end=0x5FFFFFFF)
        a.add_hook(UC_HOOK_CODE, lambda u, p, z, d: depths.append(a.reg('sp')))
        a.add_hook(UC_HOOK_MEM_WRITE, lambda u,x,p,z,v,d: writes.append((p,z)))
        cases = 0

        def run(q, expect_ok=True, *, start=0x10000000, step=3, levels_now=None,
                counts_now=None, mode=(0, 1, 1), cnf=0, flags_index=-1):
            nonlocal cases, clock_pairs, levels, spi_counts
            clock_pairs = [(start + i * step, base.FLAGS if i == flags_index else 0)
                           for i in range(5000)]
            clock_i[0] = level_i[0] = spi_i[0] = 0
            levels = list(levels_now if levels_now is not None else [1] * 5000)
            if joint:
                level_i[0] = 1
            spi_counts = list(counts_now if counts_now is not None else ([0]*5000 if joint else range(5000)))
            for p, value in zip((base.TRANSPORT, base.TIMER_READY, base.SENSOR_READY), mode):
                a.uc.mem_write(p, bytes([value]))
            a.put32(base.GPIO + 0xA0, cnf)
            a.uc.mem_write(base.PACKET, q)
            a.uc.mem_write(M.STATE + M.STATE_BYTES, b'\xA5' * 15)
            reads.clear(); writes.clear(); depths.clear(); io_writes.clear()
            a.run(M.GROUP1, count=100000)
            out = bytes(a.uc.mem_read(base.PACKET, 64))
            assert out[0] == (0xA0 if expect_ok else 0xA2), (cases, out[:16].hex())
            assert not io_writes, io_writes
            assert all(base.PACKET <= p and p + z <= base.PACKET + 64 or
                       sensor.LAYOUT.stack - 64 <= p and p + z <= sensor.LAYOUT.stack
                       for p, z in writes), writes
            assert {p for p, _ in reads} <= {base.GPIO + 0xA0, base.GPIO + 12,
                                              base.GRTC, base.GRTC + 4,
                                              M.STATE + 138}, reads[:20]
            assert a.reg('sp') == sensor.LAYOUT.stack
            assert not a.uc.reg_read(UC_ARM_REG_BASEPRI) and not a.uc.reg_read(UC_ARM_REG_PRIMASK)
            assert bytes(a.uc.mem_read(M.STATE + M.STATE_BYTES, 15)) == b'\xA5' * 15
            if expect_ok:
                assert out[3] == REPLY_LENGTH
                obs = parse_payload(out[6:6 + REPLY_LENGTH], int.from_bytes(q[8:12], 'little'))
                assert obs['valid']
                # Every event must reproduce an observed level transition and the
                # SPI value returned on that same clock iteration.  Iteration k
                # occurs at elapsed k*step; its level and counter use index k.
                indices = [k for k in range(1, level_i[0])
                           if levels[k] != levels[k-1] or (joint and
                               (k == 1 or spi_counts[k-1] % 256 != spi_counts[k-2] % 256))]
                assert [x['elapsed_ticks'] for x in obs['events']] == [k*step for k in indices]
                for ev in obs['events']:
                    k = ev['elapsed_ticks'] // step
                    assert ev['elapsed_ticks'] == k * step
                    assert ev['level'] == levels[k]
                    assert ev['spi_low'] == (spi_counts[k - 1] & 255)
            cases += 1
            return obs if expect_ok else None

        # No transitions: runs the bound, with the documented wall-clock step.
        obs = run(packet(0x456789AB), start=0x10000000)
        assert obs['time_complete'] and obs['event_count'] == int(joint)
        # One transition after each of several SPI counter increments.
        alt = [1] + [i & 1 for i in range(1, 5000)]
        obs = run(packet(0x12345678), step=5, levels_now=alt, start=0xFFFFFC00)
        assert obs['event_overflow'] and obs['event_count'] == MAX_EVENTS
        assert obs['events'][0]['elapsed_ticks'] == (5 if joint else 10)
        if joint:
            obs = run(packet(9), step=5, levels_now=[1,1,0,0,1]+[0]*4995,
                      counts_now=[255,255,0,1]+[3]*4996)
            assert obs['fall_to_counter_ticks'] == [5]
            assert obs['ambiguous_changes'] == 2
            assert obs['missed_increments'] == 1
            run(base.packet(magic=0xDD), False)
        # Invalid gate or inactive state must reject without any GPIO read.
        for q in (packet(0), base.packet(), base.packet(magic=MAGIC, target=1),
                  base.packet(magic=MAGIC, profile=1), base.packet(magic=MAGIC, length=2),
                  base.packet(magic=MAGIC, command=0x16)):
            run(q, False)
        for mode in ((1, 1, 1), (2, 1, 1)):
            run(packet(1), False, mode=mode)
        # This diagnostic only gates on wired transport.  Absent timer/sensor
        # readiness is safe for a read-only capture and yields no transitions.
        for mode in ((0, 0, 1), (0, 1, 0)):
            assert run(packet(1), True, mode=mode)['event_count'] == int(joint)
        for cnf in (1, 2, 3):
            run(packet(1), False, cnf=cnf)
        for bad in (0, 1, 2):
            run(packet(1), False, flags_index=bad)
        # Overflow bound and untouched inactive requests.
        assert cases >= 16
        return dict(cases=cases, zero_mmio_writes=True, gpio_reads_only=True,
                    ram_tail_unchanged=True, thread_stack_restored=True,
                    direct_max_stack_bytes=sensor.LAYOUT.stack - min(depths),
                    event_clock_verified=False)


def build_verified():
    if not __debug__:
        raise RuntimeError('assertions required')
    saved = base.SAMPLE, base.MAGIC, base.RELEASE, base.verify_experiment, base.experiment
    try:
        base.SAMPLE, base.MAGIC, base.RELEASE, base.verify_experiment = SAMPLE, MAGIC, RELEASE, verify
        base.experiment = experiment
        return base.build_verified()
    finally:
        base.SAMPLE, base.MAGIC, base.RELEASE, base.verify_experiment, base.experiment = saved
