"""Model: W276 worker drain-merge with exact firmware semantics.

W275 showed coalescing the msgq backlog into one callback kills
bursts (899 -> 0) at no age cost, but assumed unconditional
merge. W276 firmware merges inside the getXY clone under the
stock BASEPRI lock, only while armed (HW state == 3), only
contiguous same-token slots (lift/token transition stops), XY
saturating int16 (ssat, same as the depth-2 merge), counting
merged extras at HW+140. This model replays the W275 stall
profile (249 stalls ~3.5 beats + one 17-beat) with token flips
injected, and checks: bursts, gaps, age p99/max, displacement
conservation, token purity of merged reports, saturation bound.
"""
import random


def ssat(v):
    return max(-32768, min(32767, v))


def sim(mode, stalls, token_flips, beats=8000, delta=10, armed=True):
    """Producer 1/beat into capacity-10 queue (depth2+msgq8,
    merge-on-full preserves delta). Worker drains per mode:
    status = one callback per queued item back-to-back;
    drain276 = get pops first, then merges same-token backlog.
    Returns (gaps, bursts, age_p99, age_max, delivered, produced,
    merged_extras, impure_reports)."""
    queue = []  # (birth, dx, token)
    delivered = produced = merged = impure = 0
    report_times, ages = [], []
    token = 4
    for beat in range(beats):
        if beat in token_flips:
            token ^= 1  # lift bit flip, token 4 <-> 5
        produced += delta
        if len(queue) >= 10:
            b0, d0, t0 = queue[-1]
            queue[-1] = (b0, ssat(d0 + delta), t0)
        else:
            queue.append((beat, delta, token))
        if beat in stalls or not queue:
            continue
        if mode == 'drain276' and armed:
            # One get: first item + same-token contiguous backlog.
            b0, d0, t0 = queue.pop(0)
            total, oldest, tokens = d0, b0, {t0}
            while queue and queue[0][2] == t0:
                b1, d1, t1 = queue.pop(0)
                total = ssat(total + d1)
                tokens.add(t1)
                merged += 1
            if len(tokens) > 1:
                impure += 1
            report_times.append(beat)
            ages.append(beat - oldest)
            delivered += total
        else:
            taken, queue = queue, []
            for j, (b0, d0, t0) in enumerate(taken):
                report_times.append(beat + j * 0.01)
                ages.append(beat - b0)
                delivered += d0
    delivered += sum(d for _, d, _ in queue)
    gaps = bursts = 0
    for a, b in zip(report_times, report_times[1:]):
        if b - a > 1.5:
            gaps += 1
        elif b - a < 0.5:
            bursts += 1
    ages.sort()
    p99 = ages[int(len(ages) * 0.99)] if ages else 0
    return gaps, bursts, p99, max(ages or [0]), delivered, produced, merged, impure


def main():
    rng = random.Random(275)
    stalls, t = set(), 100
    for _ in range(249):
        ln = rng.choice([2, 3, 3, 4, 4, 5, 6])
        stalls.update(range(t, t + ln))
        t += ln + rng.randint(20, 40)
        if t > 7800:
            break
    stalls.update(range(7900, 7917))
    # Lift/token flips roughly every 1500 beats.
    flips = {1500, 3100, 4700, 6300}
    rows = []
    status = sim('status', stalls, flips)
    drain = sim('drain276', stalls, flips)
    rows.append(('status',) + status)
    rows.append(('drain276',) + drain)
    assert status[1] > 200, status          # bursts reproduced
    assert drain[1] <= len(flips), drain    # only token-split residue
    assert drain[0] <= status[0]            # gaps no worse
    assert drain[2] <= status[2] and drain[3] <= status[3]  # age tail
    assert drain[4] == drain[5] == status[4]  # displacement conserved
    assert drain[6] > 200                   # merge actually fired
    assert drain[7] == 0                    # never merges across token
    # Not armed: firmware gate leaves stock behavior untouched.
    off = sim('drain276', stalls, flips, armed=False)
    rows.append(('disarmed',) + off)
    assert off[:6] == status[:6] and off[6] == 0
    # Saturation bound: 8 queued flick samples of 6000 merge to
    # int16 cap, loss only beyond 32767 (same bound as depth-2).
    sat = sim('drain276', set(range(100, 108)), set(), beats=200, delta=6000)
    rows.append(('saturation',) + sat)
    assert sat[4] < sat[5] and sat[4] >= 32767
    # No stall: drain is a no-op (queue never backlogged at get).
    calm = sim('drain276', set(), flips)
    rows.append(('calm',) + calm)
    assert calm[6] == 0 and calm[1] == 0 and calm[4] == calm[5]
    for r in rows:
        print(r)
    print('PASS test_events276: drain-merge kills bursts, token-pure, '
          'displacement conserved, disarmed = stock')


def firmware():
    """Execute the built W276 getXY clone and delivery page."""
    import struct
    import sys
    from pathlib import Path
    lab = Path(__file__).resolve().parent
    sys.path.insert(0, str(lab.parent / "W225-LAB"))
    sys.path.insert(0, str(lab.parent.parent / "bin" / "source"))
    import firmware87
    from pair import Arm, S
    b, im = firmware87.build(extended=276)
    Q, BUF, SAMPLE, HW = 0x2300DE70, 0x2300DE98, 0x2300E04C, 0x23024000
    DEST = 0x2300F000

    def run_get(m, slots, tokens, armed=3, read_slot=0, counter=0):
        # slots: list of (dx, dy) queued from read_slot, wrapping.
        nibbles = 0
        for i, ((dx, dy), tok) in enumerate(zip(slots, tokens)):
            slot = (read_slot + i) % 8
            m.put32(BUF + slot * 4, (dx & 0xFFFF) | ((dy & 0xFFFF) << 16))
            nibbles |= tok << ((BUF + slot * 4) & 28)
        m.put32(0x2300E048, nibbles)
        m.uc.mem_write(SAMPLE, b"\0")
        m.put32(Q, Q)                    # wait list: self (no waiter)
        m.put32(Q + 8, 4)                # item size
        m.put32(Q + 12, 8)               # capacity
        m.put32(Q + 16, BUF)
        m.put32(Q + 20, BUF + 32)
        m.put32(Q + 24, BUF + read_slot * 4)
        m.put32(Q + 28, BUF + ((read_slot + len(slots)) % 8) * 4)
        m.put32(Q + 32, len(slots))
        m.uc.mem_write(HW, bytes([armed]))
        m.uc.mem_write(HW + 140, struct.pack("<H", counter))
        m.put32(DEST, 0)
        rc = m.run(b.symbols['getXY'], Q, DEST, 0xFFFFFFFF, 0xFFFFFFFF)
        dx, dy = struct.unpack("<hh", m.uc.mem_read(DEST, 4))
        return rc, dx, dy, m.u32(Q + 32), m.u32(Q + 24), \
            struct.unpack("<H", m.uc.mem_read(HW + 140, 2))[0], m.byte(SAMPLE)

    with Arm(im, layout=S.LAYOUT) as m:
        # Armed, 4 same-token backlog: one merged report.
        rc, dx, dy, count, read, ctr, tok = run_get(
            m, [(10, 1), (20, 2), (30, 3), (40, 4)], [4, 4, 4, 4])
        assert (rc, dx, dy, count, ctr, tok) == (0, 100, 10, 0, 3, 4), \
            (rc, dx, dy, count, ctr, tok)
        assert read == BUF + 16
        # Token change stops the merge; remainder stays queued.
        rc, dx, dy, count, read, ctr, tok = run_get(
            m, [(10, 0), (20, 0), (30, 0), (40, 0)], [4, 4, 5, 5])
        assert (dx, count, ctr) == (30, 2, 1), (dx, count, ctr)
        # Next get returns the token-5 pair merged, token latched 5.
        m.put32(DEST, 0)
        rc = m.run(b.symbols['getXY'], Q, DEST, 0xFFFFFFFF, 0xFFFFFFFF)
        dx, dy = struct.unpack("<hh", m.uc.mem_read(DEST, 4))
        assert (rc, dx, m.u32(Q + 32), m.byte(SAMPLE)) == (0, 70, 0, 5)
        # Disarmed: stock single pop, no counter.
        rc, dx, dy, count, read, ctr, tok = run_get(
            m, [(10, 0), (20, 0), (30, 0)], [4, 4, 4], armed=0)
        assert (dx, count, ctr) == (10, 2, 0), (dx, count, ctr)
        # Wrap: read at last slot, backlog wraps to slot 0.
        rc, dx, dy, count, read, ctr, tok = run_get(
            m, [(1, 0), (2, 0), (3, 0)], [6, 6, 6], read_slot=7)
        assert (dx, count, ctr, read) == (6, 0, 2, BUF + 8), (dx, count, ctr, hex(read))
        # Saturation bound per axis.
        rc, dx, dy, count, read, ctr, tok = run_get(
            m, [(30000, -30000), (30000, -30000)], [4, 4])
        assert (dx, dy) == (32767, -32768), (dx, dy)
        # Single item: no merge.
        rc, dx, dy, count, read, ctr, tok = run_get(m, [(7, 8)], [4], counter=9)
        assert (dx, dy, count, ctr) == (7, 8, 0, 9)
        # Delivery page 4 slots 8/9 expose merge/vote/drain counters.
        packet = 0x2300D340
        m.uc.mem_write(HW + 136, struct.pack("<HH", 111, 222))
        m.uc.mem_write(HW + 140, struct.pack("<H", 333))
        m.setreg('r4', packet)
        m.run(b.symbols['delivery264'])
        w8 = m.u32(packet + 16 + 32)
        w9 = m.u32(packet + 16 + 36)
        assert w8 == 111 | (222 << 16), hex(w8)
        assert w9 & 0xFFFF == 333, hex(w9)
    # Schema 0x0257 in the ok-common tail.
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    addr = b.symbols['hw167_okcommon']
    ins = list(Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
               .disasm(im.get(addr, 12), addr))
    assert ins[0].mnemonic == 'movw' and ins[0].op_str == 'r2, #0x257', ins[0]
    print('PASS firmware276: drain merge/token-stop/disarmed/wrap/'
          'saturation, delivery counters, schema 0x0257')


if __name__ == '__main__':
    main()
    firmware()
