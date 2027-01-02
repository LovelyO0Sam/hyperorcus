"""Offline closure models for the remaining W271-W274 residuals.

No firmware change in W275: these models decide what is safe to
implement next and what must wait for field counters.

1. Worker drain: depth2 + msgq8 + worker stall k beats.
   Burst:gap 631:249 ~= 2.53 -> typical stall k ~= 3.5 beats.
   Drain-merge (coalesce backlog into one callback) vs pacing
   (one report per beat) vs status quo: burst count, gap count,
   sample age p99/max, displacement conservation.
2. Rate-down: consumer at 4K/2K/1K against 8K producer with
   depth-2 merge: displacement conserved, saturation bound,
   lift-drop count. Supports semantics (A) auto-stop vs (B) scale.
3. Sensor stall progress watchdog: marker frozen + motion/lift
   activity distinguishes stall from true stillness; false
   trigger rate under still/lift/frozen injections.
4. Sentinel stamp == 1616 aux path: nominal publish expiry
   probability vs rescue-to-1664 phase shift tradeoff.
"""
import random
import statistics


def worker_sim(mode, stalls, beats=8000):
    """Producer 1/beat into depth2+msgq8 (capacity 10, merge on
    full preserves delta). Worker drains: status quo all at once,
    merge = coalesce backlog to 1 report, pacing = 1/beat.
    stalls: set of beats where worker does not run.
    Returns (gaps, bursts, age_p99, age_max, delivered, produced).
    Interval >1.5 beats = gap, <0.5 beat = burst (INPUTLAB-like).
    """
    queue = []  # (birth_beat, delta)
    delivered = produced = 0
    report_times = []
    ages = []
    overflow_merge = 0
    for beat in range(beats):
        produced += 10
        if len(queue) >= 10:
            b0, d0 = queue[-1]
            queue[-1] = (b0, d0 + 10)
            overflow_merge += 1
        else:
            queue.append((beat, 10))
        if beat in stalls or not queue:
            continue
        if mode == 'status':
            take = len(queue)
        elif mode == 'merge':
            take = len(queue)  # one report carrying all
        else:  # pacing
            take = 1
        taken, queue = queue[:take], queue[take:]
        if mode == 'merge':
            report_times.append(beat)
            ages.append(beat - taken[0][0])
            delivered += sum(d for _, d in taken)
        else:
            for j, (b0, d0) in enumerate(taken):
                # back-to-back callbacks: same beat, sub-beat spacing
                report_times.append(beat + j * 0.01)
                ages.append(beat - b0)
                delivered += d0
    delivered += sum(d for _, d in queue)
    gaps = bursts = 0
    for a, b in zip(report_times, report_times[1:]):
        if b - a > 1.5:
            gaps += 1
        elif b - a < 0.5:
            bursts += 1
    ages.sort()
    p99 = ages[int(len(ages) * 0.99)] if ages else 0
    return gaps, bursts, p99, max(ages or [0]), delivered, produced


def rate_down(consumer_period, beats=8000, delta=3000):
    """8K producer, consumer every consumer_period beats, depth-2
    merge-on-full with int16 saturation; lift every 997 beats."""
    depth, spare, delivered, produced, sat, lift_drop = 0, 0, 0, 0, 0, 0
    oldest = 0
    for beat in range(beats):
        lift = beat % 997 == 996
        produced += 0 if lift else delta
        if depth < 2:
            depth += 1
            if depth == 1:
                oldest = 0 if lift else delta
            else:
                spare = 0 if lift else delta
        elif lift:
            lift_drop += 1
        else:
            if spare + delta > 32767:
                sat += 1
            spare = min(spare + delta, 32767)
        if beat % consumer_period == consumer_period - 1 and depth:
            delivered += oldest
            depth -= 1
            if depth == 1:
                oldest, spare = spare, 0
    delivered += (oldest if depth >= 1 else 0) + (spare if depth == 2 else 0)
    return delivered, produced, sat, lift_drop


def stall_watchdog(scenario, beats=16000, threshold=8000):
    """Marker frozen detection: count polls with unchanged marker
    while motion or lift activity present; stillness resets.
    Returns trigger beat or None."""
    frozen = 0
    for beat in range(beats):
        if scenario == 'still':
            activity, marker_changes = False, False
        elif scenario == 'lift':
            activity, marker_changes = beat % 2000 < 100, False
        elif scenario == 'frozen':
            activity, marker_changes = True, False
        else:  # normal motion
            activity, marker_changes = True, beat % 3 != 0
        if marker_changes or not activity:
            frozen = 0
        else:
            frozen += 1
            if frozen >= threshold:
                return beat
    return None


def main():
    rng = random.Random(275)
    rows = []
    # 1. Worker stalls: 249 events, length ~3.5 beats (2-6), plus
    #    one 17-beat extreme (2.08ms max gap).
    stalls = set()
    t = 100
    for _ in range(249):
        ln = rng.choice([2, 3, 3, 4, 4, 5, 6])
        stalls.update(range(t, t + ln))
        t += ln + rng.randint(20, 40)
        if t > 7800:
            break
    stalls.update(range(7900, 7917))
    res = {}
    for mode in ('status', 'merge', 'pacing'):
        res[mode] = worker_sim(mode, stalls)
        rows.append((mode,) + res[mode])
        assert res[mode][4] == res[mode][5]  # displacement conserved
    assert res['merge'][1] == 0 and res['status'][1] > 200
    assert res['merge'][0] <= res['status'][0]
    assert res['merge'][3] <= res['pacing'][3]  # age max no worse
    # 2. Rate-down: 4K/2K/1K consumer.
    for period, name in ((2, '4K'), (4, '2K'), (8, '1K')):
        d, p, sat, lift = rate_down(period)
        rows.append((name, d, p, sat, lift))
        assert d <= p
    d4 = rate_down(2)
    assert d4[0] == d4[1]  # 4K: merge keeps everything at delta 3000
    big = rate_down(8, delta=6000)  # 1K fast flick saturates int16
    rows.append(('1K-big',) + big)
    assert big[2] > 0 and big[0] < big[1]
    # 3. Stall watchdog: only frozen-with-activity triggers.
    assert stall_watchdog('still') is None
    assert stall_watchdog('lift') is None
    assert stall_watchdog('normal') is None
    trig = stall_watchdog('frozen')
    rows.append(('stall-trigger-beat', trig))
    assert trig is not None and trig < 8100
    # 4. Sentinel: nominal dummy 1628, stamp 1616, ADVANCE 12 ->
    #    publish 1628 == compare (race); rescue 1664 always ahead
    #    but shifts marker phase +36..48 if capture truly failed
    #    early. Quantify only; decision needs capture-fail rate.
    rows.append(('sentinel-margin', 1628 - (1616 + 12)))
    for r in rows:
        print(r)
    print('PASS test_models275: drain-merge kills bursts, rate-down '
          'conserves at 4K, stall watchdog discriminates')


if __name__ == '__main__':
    main()
