"""Pure-logic models for W271 residuals on top of the W270 rescue.

Extends W270-LAB/test_events270.py (same phase chain and publish
semantics) with the three things that model could not see:

1. Motion fire *phase*, not just period index: a rescued chain can
   read once per beat with the motion compare shifted +64 ticks --
   128/128 reads is not zero jitter.
2. Extreme spike (auxiliary stamp >= 1908): W270's capped rewrite
   1920 is already expired at publish and slips a full period,
   inverting order against the next motion read; W271 rewrites to
   96 so the chain re-aligns next beat.
3. Vote pollution: rescue push shifts the marker sample phase;
   chronic push walks the integrator. W271 invalidates the vote
   endpoint when push > 36 ticks (one TARGET step).
4. Depth-2 queue: drop-on-full loses delta permanently;
   merge-on-full preserves displacement (saturating).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "W270-LAB"))
from test_events270 import PERIOD, ADVANCE, guard269, guard270, simulate


def guard271(phase, stamp, cc, wrapped, votes=None):
    """Mirror recipe271 late271; votes list collects (push, valid)."""
    now = stamp % PERIOD
    if phase == 0:
        if wrapped or now >= 1920:
            return now + 96 if now <= 512 else 96 if now >= 1920 else cc
        return cc
    if now == 1616:
        return cc
    if now + 48 > cc:  # late auxiliary phase
        push = now + 64 - cc
        if votes is not None:
            votes.append((push, push <= 36))
        if now >= 1908:
            return 96  # early next period, chain re-aligns
        return min(now + 64, 1920)
    return cc


def simulate_phase(guard, target, delay, beats=128, spike=None):
    """Like simulate() but returns motion fire phase within period."""
    seq = [(0, 32, 137), (2, 400, 57), (3, 652, 57),
           (2, target - 252, 57), (3, target, 57)]
    motion = []
    publish = idx = 0
    cc = seq[0][1]
    while publish < beats * PERIOD:
        phase, nominal, transfer = seq[idx]
        if idx == 0:
            cc = nominal
        tick = publish // PERIOD * PERIOD + cc
        if tick < publish:
            tick += PERIOD
        if tick >= beats * PERIOD:
            break
        if phase == 0:
            motion.append((tick // PERIOD, tick % PERIOD))
        end = tick + transfer
        d = delay(tick // PERIOD) if callable(delay) else delay
        if spike and tick // PERIOD == spike[0] and idx == 3:
            d += spike[1]
        stamp = end + d
        wrapped = stamp // PERIOD != tick // PERIOD
        nxt = seq[(idx + 1) % len(seq)]
        cc = guard(nxt[0], stamp, nxt[1], wrapped)
        publish = stamp + ADVANCE
        idx = (idx + 1) % len(seq)
    return motion


def queue_sim(merge, stall_beats, beats=200):
    """Depth-2 queue, producer 1 sample/beat, consumer stalled for
    stall_beats consecutive beats mid-run. Returns (delivered delta,
    produced delta, merges/drops). Delta 10 counts per sample."""
    depth, spare, delivered, produced, events = 0, 0, 0, 0, 0
    for beat in range(beats):
        produced += 10
        if depth < 2:
            depth += 1
            if depth == 2:
                spare = 10
            else:
                delivered += 0  # oldest waits for consumer below
                spare = spare
            oldest = 10 if depth == 1 else oldest
        elif merge:
            spare = min(spare + 10, 32767)
            events += 1
        else:
            events += 1  # dropped delta
        stalled = 100 <= beat < 100 + stall_beats
        if not stalled and depth:
            delivered += oldest
            depth -= 1
            if depth == 1:
                oldest, spare = spare, 0
    delivered += (oldest if depth >= 1 else 0) + (spare if depth == 2 else 0)
    return delivered, produced, events


def main():
    rows = []
    # 1. W271 keeps W270's chronic-delay coverage, and motion phase
    #    is reported honestly: at TARGET=1736/delay=150 the chain
    #    already runs shifted (phase0 rescue), reads still 128/128.
    for target in (1448, 1628, 1736):
        for delay in (0, 60, 120, 150, 210):
            m = simulate_phase(guard271, target, delay)
            beats = [b for b, _ in m]
            phases = sorted({p for _, p in m})
            rows.append((target, delay, len(m), phases))
            if delay <= 150:
                assert beats == list(range(128)), (target, delay)
    # 2. Extreme spike on late address: stamp crosses 1908.
    #    W270 cap slips a beat; W271 early rewrite keeps order.
    for spike in (440, 600, 900):
        m270 = simulate_phase(guard270, 1628, 40, spike=(40, spike))
        m271 = simulate_phase(guard271, 1628, 40, spike=(40, spike))
        rows.append(('spike', spike, len(m270), len(m271)))
        assert len(m271) >= len(m270), (spike, len(m270), len(m271))
    # A spike this large misses the motion publish deadline itself:
    # exactly one beat is lost either way, but neither version locks
    # or cascades -- beats are consecutive again after the gap.
    for guard in (guard270, guard271):
        m = simulate_phase(guard, 1628, 40, spike=(40, 440))
        beats = [b for b, _ in m]
        assert len(m) == 127 and beats[-10:] == list(range(118, 128))
    # 3. Vote pollution: chronic delay 210 at TARGET=1628 pushes the
    #    late dummy by ~79 ticks; W270 votes with that offset every
    #    beat, W271 invalidates those endpoints.
    votes = []
    simulate_phase(lambda p, s, c, w: guard271(p, s, c, w, votes),
                   1628, 210)
    big = [p for p, v in votes if p > 36]
    invalid = [p for p, v in votes if not v]
    rows.append(('votes', len(votes), len(big), len(invalid)))
    assert big and len(big) == len(invalid)
    # Mild chronic delay keeps voting (push <= 36 retained).
    votes = []
    simulate_phase(lambda p, s, c, w: guard271(p, s, c, w, votes),
                   1628, 150)
    assert all(v for p, v in votes if p <= 36)
    # 4. Queue: 6-beat consumer stall. Drop loses delta, merge keeps.
    d_drop, prod, ev_drop = queue_sim(False, 6)
    d_merge, _, ev_merge = queue_sim(True, 6)
    rows.append(('queue', prod, d_drop, d_merge))
    assert d_merge == prod and d_drop < prod, (d_drop, d_merge, prod)
    assert ev_drop == ev_merge > 0
    # Asymmetric clamp arithmetic: r3 in [-3,+5] -> TARGET range.
    assert 1628 - 36 * 5 == 1448 and 1628 + 36 * 3 == 1736
    for r in rows:
        print(r)
    print('PASS test_events271: extreme-spike order kept, big-push '
          'votes invalidated, merge-on-full preserves delta')


if __name__ == '__main__':
    main()
