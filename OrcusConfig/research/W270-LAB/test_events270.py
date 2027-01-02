"""Pure-logic phase-chain model for the W270 expired-compare rescue.

No stock hex, no Unicorn: this models only the TIMER compare publish
semantics that W269 got wrong and W270 fixes.

Chain per beat (adaptive, 07:42 write omitted; it only adds slack):
  phase0 motion CC0=32 (7B, END +137)
  phase2 early address CC4=400 (1B, END +57)
  phase3 early dummy CC3=652 (1B, END +57)
  phase2 late address CC4=TARGET-252 (1B, END +57)
  phase3 late dummy CC3=TARGET (1B, END +57) -> phase0

The guard runs at stamp = END + isr_delay; hw_advance publishes
advance_latency ticks later. A published compare fires at the next
tick congruent to CC mod PERIOD at/after publish; if the counter has
already passed CC in that period it fires one full period late --
the structural 4 kHz lock. Guard decisions mirror recipe269 /
recipe270 branch-for-branch for the adaptive path.
"""
PERIOD = 1997
ADVANCE = 12  # guard decision -> publisher store, ticks (model value)


def guard269(phase, stamp, cc, wrapped):
    """Return the compare value hw_advance will publish."""
    now = stamp % PERIOD
    if wrapped or now >= 1920:
        if phase == 0:  # rescue266 retargets CC0 only
            return now + 96 if now <= 512 else 96 if now >= 1920 else cc
        return cc  # auxiliary compare published as-is, expired or not
    if phase == 0:
        return cc  # unguarded below 1920
    if now == 1616:
        return cc  # sentinel: count only
    return cc  # late: count only, publish expired


def guard270(phase, stamp, cc, wrapped):
    now = stamp % PERIOD
    if phase == 0:
        if wrapped or now >= 1920:
            return now + 96 if now <= 512 else 96 if now >= 1920 else cc
        return cc
    if now == 1616:
        return cc  # sentinel stamp never trusted for a rewrite
    if wrapped or now >= 1920 or now + 48 > cc:
        if now + 48 <= cc and not wrapped and now < 1920:
            return cc
        if now + 48 <= cc and wrapped:
            return cc  # wrapped but compare still ahead: nominal
        return min(now + 64, 1920)  # late270 in-period rescue
    return cc


def simulate(guard, target, delay, beats=128, spike=None):
    """delay: ISR service delay after END (ticks), int or callable(beat).
    spike: optional (beat, extra_delay) one-shot. Returns motion fire
    beats (period index of each phase-0 fire)."""
    seq = [(0, 32, 137), (2, 400, 57), (3, 652, 57),
           (2, target - 252, 57), (3, target, 57)]
    motion = []
    publish = 0
    idx = 0
    cc = seq[0][1]
    guard_events = 0
    while publish < beats * PERIOD:
        phase, nominal, transfer = seq[idx]
        if idx == 0:
            cc = nominal
        # Fire at next tick == cc (mod PERIOD) at/after publish.
        tick = publish // PERIOD * PERIOD + cc
        if tick < publish:
            tick += PERIOD
        if tick >= beats * PERIOD:
            break
        if phase == 0:
            motion.append(tick // PERIOD)
        end = tick + transfer
        d = delay(tick // PERIOD) if callable(delay) else delay
        if spike and tick // PERIOD == spike[0] and idx == 3:
            d += spike[1]
        stamp = end + d
        wrapped = stamp // PERIOD != tick // PERIOD
        nxt = seq[(idx + 1) % len(seq)]
        new_cc = guard(nxt[0], stamp, nxt[1], wrapped)
        if new_cc != nxt[1]:
            guard_events += 1
        cc = new_cc
        publish = stamp + ADVANCE
        idx = (idx + 1) % len(seq)
    return motion, guard_events


def main():
    rows = []
    # Chronic ISR delay sweep: the field failure is a *stable* 4 kHz,
    # so the delay only has to exceed one window every cycle.
    for target in (1448, 1628, 1736):
        for delay in (0, 60, 120, 150):
            m269, _ = simulate(guard269, target, delay)
            m270, ev = simulate(guard270, target, delay)
            rows.append((target, delay, len(m269), len(m270), ev))
            # W270 keeps one read per beat across the sweep: 150
            # ticks (9.4 us) of chronic ISR delay at every END is
            # rescued in-period at every transition. (Beyond ~180
            # ticks x5 transitions the chain physically exceeds one
            # period; see the extreme-delay check below.)
            assert len(m270) == 128, (target, delay, len(m270))
            assert m270 == list(range(128)), (target, delay)
    # The W269 lock exists in-model: a chronic delay that eats one
    # 252-tick marker window every cycle collapses the read rate.
    m269, _ = simulate(guard269, 1628, 210)
    m270, _ = simulate(guard270, 1628, 210)
    assert len(m269) <= 66 and len(m270) == 128, (len(m269), len(m270))
    rows.append((1628, 210, len(m269), len(m270), -1))
    # Sporadic spike on the late address (dummy compare expires): W269 drops a beat, W270 does not.
    m269, _ = simulate(guard269, 1628, 40, spike=(40, 260))
    m270, _ = simulate(guard270, 1628, 40, spike=(40, 260))
    assert len(m270) == 128 and m270 == list(range(128))
    assert len(m269) < 128, len(m269)
    # Extreme chronic delay: rescue cap (1920) is eventually exceeded
    # and beats slip, but W270 must not do worse than W269.
    for delay in (240, 320):
        m269, _ = simulate(guard269, 1736, delay)
        m270, _ = simulate(guard270, 1736, delay)
        assert len(m270) >= len(m269), (delay, len(m269), len(m270))
        rows.append((1736, delay, len(m269), len(m270), -1))
    for r in rows:
        print('TARGET=%d delay=%3d  W269 reads=%3d  W270 reads=%3d  rescues=%d' % r)
    print('PASS test_events270: expired-compare lock reproduced for '
          'W269, in-period rescue holds 128/128 for W270')


if __name__ == '__main__':
    main()
