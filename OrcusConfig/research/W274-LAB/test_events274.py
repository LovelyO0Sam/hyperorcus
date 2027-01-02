"""Model: stale re-seed vs keep-center under temperature drift.

Vote loop abstraction from recipe264: center U tracks frame
period U*1.36us*(1+drift); each poll with valid marker votes
toward the drifted optimum, net score threshold moves center
one step. 12 undecided polls -> stale: W273 resets center to
seed, W274 keeps learned center. Still intervals inject
undecided polls. Metric: polls with |center-optimum| > 1
(empty/multi-frame risk) over still-move cycles.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "W273-LAB"))


def sim(keep_center, drift=0.05, seed=91, cycles=6, move=400, still=60):
    optimum = seed / (1 + drift)  # U that restores nominal period
    center, net, stale, bad, polls = float(seed), 0, 0, 0, 0
    for _ in range(cycles):
        for phase in ('move', 'still'):
            for _ in range(move if phase == 'move' else still):
                polls += 1
                if abs(center - optimum) > 1:
                    bad += 1
                if phase == 'still':
                    stale += 1
                    if stale >= 12:
                        stale = 0
                        net = 0
                        if not keep_center:
                            center = float(seed)
                    continue
                stale = 0
                err = optimum - center
                if abs(err) > 0.5:
                    net += 4 if abs(net) >= 4 else 1
                    if net >= 6:
                        center += 1 if err > 0 else -1
                        net = 0
                else:
                    net = 0
    return bad, polls, center, optimum


def main():
    rows = []
    for drift in (0.03, 0.05, 0.09, -0.05):
        b273 = sim(False, drift)
        b274 = sim(True, drift)
        rows.append((drift, b273[0], b274[0], round(b274[3], 1)))
        assert b274[0] < b273[0], (drift, b273, b274)
    # No drift: keep-center is a no-op.
    assert sim(False, 0.0)[0] == sim(True, 0.0)[0]
    # Invalidation counter arithmetic: u16 wrap documented.
    assert (65535 + 1) & 0xFFFF == 0
    for r in rows:
        print(r)
    print('PASS test_events274: keep-center cuts drift re-acquisition')


if __name__ == '__main__':
    main()
