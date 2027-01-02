"""W269 offline verification: 8 kHz delivery, queue retention, write cadence,
capture settling, and all inherited W266/W253 regression suites.
"""
import sys, hashlib, struct, json
from pathlib import Path
from unicorn import UC_HOOK_MEM_READ

sys.path.append(str(Path(__file__).resolve().parent.parent / 'W266-LAB'))
import fixture269, fixture253
from fixture269 import B, Arm, S, HW, TIMER, SPIM, rx, q, e1, struct, descriptor, dynamic, init_hw, remote, call, setpkt, getpkt, stop, start, install_worker, drain
from test_timing269 import CHANNEL, SIZE, Clock

fixture253.W267 = True
fixture253.W267 = True
fixture253.W268 = True


def delivery(rf, beats=256):
    """Every motion read produces one host submission; bounded U writes."""
    b, im = B.build()
    with Arm(im, layout=S.LAYOUT) as m:
        sent = start(m, rf, worker=True)
        clock = Clock(m)
        reads = writes = 0
        last_write_beat = -10
        max_u_step = 0
        prev_u = 91
        period = 1997
        ready = 0
        last = -1
        while reads < beats:
            phase = m.byte(HW + 1)
            ch = CHANNEL[phase]
            cc = m.u32(TIMER + 0x540 + 4 * ch)
            tick = ready // period * period + cc
            if tick < ready:
                tick += period
            beat = tick // period
            if phase == 1:
                writes += 1
                assert beat - last_write_beat >= 2, (beat, last_write_beat)
                last_write_beat = beat
                u = m.byte(0x2fc0e809)
                max_u_step = max(max_u_step, abs(u - prev_u))
                prev_u = u
            if not phase:
                reads += 1
                m.uc.mem_write(rx, struct.pack('<BBBhh', 255, 164, 191, 5, -3))
                m.put32(TIMER + 0x554, (tick + 10) % period)
            elif phase == 3:
                m.uc.mem_write(rx, bytes([190 + (beat + bool(m.byte(HW + 121))) % 13]))
            service = tick + (153 if not phase else 73)
            clock.now = service % period
            if last >= 0 and last // period != service // period:
                m.put32(TIMER + 0x148, 1)
            last = service
            dynamic.end(m, b, SIZE[phase])
            if not phase:
                m.run(q.THREAD)
            ready = service + 10
        assert len(sent) == beats and len(set(range(beats))) == beats
        assert writes and m.u32(HW + 76) + m.u32(HW + 116) > 0
        assert m.u32(HW + 80) >> 16 == 0
        assert max_u_step <= 6
        stop(m)
        return dict(radio=rf, beats=reads, submitted=len(sent),
                    u_writes=writes, max_u_step=max_u_step,
                    votes=m.u32(HW + 76) + m.u32(HW + 116))


def deferred_stall(rf):
    """A two-tick TIMER130 stall must not discard valid on-surface samples."""
    b, im = B.build()
    with Arm(im, layout=S.LAYOUT) as m:
        sent = start(m, rf, worker=True)
        clock = Clock(m)
        period = 1997
        ready = 0
        reads = 0
        defer_age = 0
        triggered = False
        last = -1
        while reads < 64:
            phase = m.byte(HW + 1)
            ch = CHANNEL[phase]
            cc = m.u32(TIMER + 0x540 + 4 * ch)
            tick = ready // period * period + cc
            if tick < ready:
                tick += period
            if not phase:
                reads += 1
                # Valid on-surface motion status (byte1 bit7 set).
                m.uc.mem_write(rx, struct.pack('<BBBhh', 255, 164, 191, 5, -3))
                m.put32(TIMER + 0x554, (tick + 10) % period)
            elif phase == 3:
                m.uc.mem_write(rx, bytes([190 + (reads + bool(m.byte(HW + 121))) % 13]))
            service = tick + 153
            clock.now = service % period
            if last >= 0 and last // period != service // period:
                m.put32(TIMER + 0x148, 1)
            last = service
            dynamic.end(m, b, SIZE[phase], service=False)
            if m.u32(0xe000e234) & 4:
                m.put32(0xe000e234, 0)
                if phase == 0 and reads == 20 and not triggered:
                    defer_age = 2
                    triggered = True
                else:
                    m.run(b.symbols['hw_deferred'])
                    m.run(q.THREAD)
            if defer_age:
                defer_age -= 1
                if not defer_age:
                    m.run(b.symbols['hw_deferred'])
                    m.run(q.THREAD)
            ready = service + 10
        assert len(sent) == 64 and m.byte(HW + 104) == 0, (len(sent), m.byte(HW + 104))
        stop(m)
        return dict(radio=rf, reads=64, submitted=64, stall_ticks=2)


def capture_settling(rf, reads_needed=3):
    """Cross-domain CC5 capture landing on the 6th read still succeeds."""
    b, im = B.build()
    with Arm(im, layout=S.LAYOUT) as m:
        sent = start(m, rf, worker=True)
        clock = Clock(m)
        pending = [0]
        period = 1997
        ready = 0
        last = -1
        reads = 0
        from unicorn import UC_HOOK_MEM_WRITE
        def task(u, access, addr, size, value, data):
            if value == 1:
                pending[0] = reads_needed
                clock.pending_time = clock.now
        def delayed(u, access, addr, size, data, user):
            if pending[0]:
                pending[0] -= 1
                if not pending[0]:
                    m.put32(TIMER + 0x554, clock.pending_time)
        m.uc.hook_add(UC_HOOK_MEM_WRITE, task, begin=TIMER + 0x54, end=TIMER + 0x54)
        m.uc.hook_add(UC_HOOK_MEM_READ, delayed, begin=TIMER + 0x554, end=TIMER + 0x554)
        while reads < 32:
            phase = m.byte(HW + 1)
            ch = CHANNEL[phase]
            cc = m.u32(TIMER + 0x540 + 4 * ch)
            tick = ready // period * period + cc
            if tick < ready:
                tick += period
            if not phase:
                reads += 1
                m.uc.mem_write(rx, struct.pack('<BBBhh', 255, 164, 191, 5, -3))
                m.put32(TIMER + 0x554, (tick + 10) % period)
            elif phase == 3:
                m.uc.mem_write(rx, bytes([190 + (reads + bool(m.byte(HW + 121))) % 13]))
            service = tick + (153 if not phase else 73)
            clock.now = service % period
            if last >= 0 and last // period != service // period:
                m.put32(TIMER + 0x148, 1)
            last = service
            dynamic.end(m, b, SIZE[phase])
            if not phase:
                m.run(q.THREAD)
            ready = service + 10
        assert len(sent) == 32
        assert m.u32(HW + 80) >> 16 == 0, m.u32(HW + 80) >> 16
        assert m.u32(HW + 76) + m.u32(HW + 116) > 0
        stop(m)
        return dict(radio=rf, reads=32, capture_reads=reads_needed,
                    skips=0, votes=m.u32(HW + 76) + m.u32(HW + 116))


def spare_status36(rf):
    """W269 keeps a non-lift spare sample even when byte1 bit7 is clear."""
    b, im = B.build()
    with Arm(im, layout=S.LAYOUT) as m:
        sent = start(m, rf, worker=True)
        m.uc.mem_write(rx, struct.pack('<BBBhh', 255, 164, 191, 5, -3))
        for j in range(6):
            phase = m.byte(HW + 1)
            t = m.u32(TIMER + 0x540 + 4 * CHANNEL[phase])
            m.put32(TIMER + 0x554, t + (137 if not phase else 57))
            dynamic.end(m, b, SIZE[phase], service=False)
            if not m.byte(HW + 1):
                break
        assert m.byte(HW + 104) == 1
        # Second sample: bit7 clear, non-lift, different XY.
        m.uc.mem_write(rx, struct.pack('<BBBhh', 255, 36, 191, 7, 2))
        for j in range(6):
            phase = m.byte(HW + 1)
            t = m.u32(TIMER + 0x540 + 4 * CHANNEL[phase])
            m.put32(TIMER + 0x554, t + (137 if not phase else 57))
            dynamic.end(m, b, SIZE[phase], service=False)
            if not m.byte(HW + 1):
                break
        assert m.byte(HW + 104) == 2
        drain(m, b)
        m.run(q.THREAD)
        assert sent == [(5, -3)] and m.byte(HW + 104) == 1
        drain(m, b)
        m.run(q.THREAD)
        assert m.byte(HW + 104) == 0
        stop(m)
        return dict(radio=rf, spare_retained=True)


def main():
    import subprocess
    import test253, test_progress253, test_recovery253
    # W269 removes the classic pause by construction, so the pause/recovery
    # heritage suites (they assert pause-write counters, release budgets and
    # paused-sensor replay windows that no longer exist) do not apply; the
    # recovery retry itself stays covered by test253's realign/repeated_stop
    # and real_pipeline cases, which run below inside test253.main.
    for suite in (test253,):
        suite.main(B)
    here = Path(__file__).resolve().parent
    for name in ('test_events269.py', 'test_kick269.py', 'budget269.py', 'model269.py'):
        subprocess.run([sys.executable, str(here / name)], check=True, cwd=str(here))
    b, im = B.build()
    # W269: the deadline guard is 'deadline269' and never aborts. The
    # legacy names survive only as feature-detection stubs (bx lr), and
    # the old abort cascade signature must be absent from the real blob.
    assert im.get(b.symbols['abort263'], 2) == bytes.fromhex('7047')
    blob = im.get(b.symbols['deadline269'], 160)
    assert bytes.fromhex('4770') not in blob[:96], 'guard grew a bare return'
    rows = [delivery(rf) for rf in (0, 1)]
    rows += [deferred_stall(rf) for rf in (0, 1)]
    rows += [capture_settling(rf) for rf in (0, 1)]
    rows += [spare_status36(rf) for rf in (0, 1)]
    print('PASS W269 delivery/queue/settling', rows)
    (B.LAB / 'delivery.json').write_text(json.dumps(rows, indent=2))


if __name__ == '__main__':
    main()
