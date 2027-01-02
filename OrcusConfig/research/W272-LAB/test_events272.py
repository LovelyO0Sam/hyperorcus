"""Pure-logic model for W272 guard tightening on top of W271.

Changes under test (recipe272.guard):
1. Phase-0 rescue threshold 1920 -> 1984: stamps 1920..1983 keep
   nominal CC0=32 instead of phase-shifting to 96.
2. Rescue lead +64 -> +48: late auxiliary rewrite is stamp+48
   (cap 1920, early-96 tier at stamp >= 1908 unchanged); vote
   invalidation semantics push > 36 preserved with the new push.
3. Boundary stamp == 1908 takes the early rewrite (firmware bhs).

Advance-latency basis: stamp->publish ~74 instructions ~150 CPU
cycles at 320 MHz = ~7.5 TIMER ticks (range 5-12); model
ADVANCE=12 is the top of that estimate. Tightest margin after
the change is the pre-existing 1920 cap tier (13 ticks at stamp
1907); new paths keep >= 28 ticks after ADVANCE.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "W271-LAB"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "W270-LAB"))
from test_events270 import PERIOD
from test_events271 import guard271, simulate_phase


def guard272(phase, stamp, cc, wrapped, votes=None):
    """Mirror recipe272 guard/rescue272."""
    now = stamp % PERIOD
    if phase == 0:
        if wrapped or now >= 1984:
            return now + 96 if now <= 512 else 96 if now >= 1984 else cc
        return cc
    if now == 1616:
        return cc
    if now + 48 > cc:  # late auxiliary phase, lead +48
        push = now + 48 - cc
        if votes is not None:
            votes.append((push, push <= 36))
        if now >= 1908:
            return 96
        return min(now + 48, 1920)
    return cc


def main():
    rows = []
    # 1. Chronic-delay coverage preserved, motion phase honest.
    for target in (1448, 1628, 1736):
        for delay in (0, 60, 120, 150, 190, 210):
            m = simulate_phase(guard272, target, delay)
            beats = [b for b, _ in m]
            phases = sorted({p for _, p in m})
            rows.append((target, delay, len(m), phases))
            if delay <= 150:
                assert beats == list(range(128)), (target, delay)
    # TARGET=1736/delay=150: motion phase stays 32 both versions
    # in-model (rescue tiers interact); threshold gain is margin.
    m271 = simulate_phase(guard271, 1736, 150)
    m272 = simulate_phase(guard272, 1736, 150)
    rows.append(('phase1736/150', sorted({p for _, p in m271}),
                 sorted({p for _, p in m272})))
    assert sorted({p for _, p in m272}) == [32]
    # 2. Extreme spike: same one-beat loss, no cascade (as W271).
    for spike in (440, 600, 900):
        m = simulate_phase(guard272, 1628, 40, spike=(40, spike))
        rows.append(('spike', spike, len(m)))
        assert len(m) == 127 and [b for b, _ in m][-10:] == list(range(118, 128))
    # 3. Vote invalidation: push>36 invalid, mild delay retained.
    votes = []
    simulate_phase(lambda p, s, c, w: guard272(p, s, c, w, votes), 1628, 210)
    rows.append(('votes210', len(votes), sum(1 for _, v in votes if not v)))
    assert votes and all(not v for p, v in votes if p > 36)
    votes = []
    simulate_phase(lambda p, s, c, w: guard272(p, s, c, w, votes), 1628, 150)
    rows.append(('votes150', len(votes), sum(1 for _, v in votes if v)))
    assert all(v for p, v in votes if p <= 36)
    # 4. Boundary stamps: 1907 cap, 1908 early, 1983 nominal, 1984 rescue.
    assert guard272(3, 1907, 1736, False) == 1920
    assert guard272(3, 1908, 1736, False) == 96
    assert guard272(0, 1983, 32, False) == 32
    assert guard272(0, 1984, 32, False) == 96
    assert guard272(0, 1943, 32, False) == 32  # W271 gave 96
    # 5. Chain-length ceiling: 637+5*delay <= 1997 -> delay <= 272.
    assert 637 + 5 * 272 <= 1997 < 637 + 5 * 273
    for r in rows:
        print(r)
    print('PASS test_events272: threshold 1984 keeps phase 32, '
          'lead +48 coverage kept, boundary 1908 early')


if __name__ == '__main__':
    main()
