"""AUDIT342 adaptive closed-loop drift simulation on
actual edge281/edge276 code. No firmware change."""
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from pair import Arm, S

HW = 0x23024000


def run_scenario(m, b, gainrun, true_u, beats, kind_fn=None):
    m.uc.mem_write(HW, bytes(256))
    m.uc.mem_write(HW + 80, bytes([91, 91]))  # U, center
    m.uc.mem_write(HW + 124, bytes([0, 148, 219, gainrun]))
    max_err = 0
    centers = []
    for i in range(beats):
        tu = true_u(i)
        center = m.byte(HW + 81)
        if center < tu:
            prev, early, late = 1, 1, 2   # early vote +1
        elif center > tu:
            prev, early, late = 1, 2, 2   # late vote -1
        else:
            prev, early, late = 1, 1, 1   # repeat, no vote
        kind = kind_fn(i) if kind_fn else 1
        m.uc.mem_write(HW + 40, bytes([prev, early, 0, late]))
        m.setreg('r0', kind)
        m.setreg('r2', 219)
        m.setreg('r4', HW)
        m.setreg('r6', HW + 64)
        m.run(b.symbols['edge281'])
        u, center, target = (m.byte(HW + 80), m.byte(HW + 81),
                             m.u32(HW + 112))
        assert 80 <= u <= 105 and 80 <= center <= 105
        assert 1448 <= target <= 1736, target
        if i > beats // 4:
            max_err = max(max_err, abs(center - tu))
        centers.append(center)
    return centers, max_err


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    with Arm(im, layout=S.LAYOUT) as m:
        for base in (0x5F9A3000, 0x2FC0E000):
            try:
                m.uc.mem_map(base, 0x1000)
            except Exception:
                pass
        # Temperature drift: true U 91 -> 95.5 (+5%) -> 86.5
        # (-5%) over 150000 beats each leg, gain2/run24.
        def drift(i):
            if i < 150000:
                return 91 + 4.5 * i / 150000
            return 95.5 - 9.0 * (i - 150000) / 150000
        centers, err = run_scenario(m, b, 24 | 2, drift, 300000)
        print(f'drift +-5%: center {centers[0]}->{max(centers)}'
              f'->{centers[-1]}, max tracking err after '
              f'warmup {err:.1f} U')
        assert err <= 2.5, err
        # Step changes across full U range.
        for seed_true in (80, 85, 100, 105):
            centers, err = run_scenario(
                m, b, 24 | 2, lambda i, t=seed_true: t, 4000)
            print(f'step to U{seed_true}: center ends '
                  f'{centers[-1]}, err {err:.1f}')
            assert abs(centers[-1] - seed_true) <= 1
        # Gain 0: fixed center regardless of votes.
        centers, _ = run_scenario(m, b, 24 | 0, lambda i: 100, 2000)
        assert set(centers) == {91}, set(centers)
        print('gain0: center fixed at seed 91 under votes')
        # Threshold 248 (slowest): still acquires, slower.
        centers, err = run_scenario(m, b, 248 | 2,
                                    lambda i: 95, 20000)
        print(f'run248 step95: center ends {centers[-1]}')
        assert centers[-1] >= 94
        # Stale/lift bursts: kind0 every 10th beat and a
        # 500-beat silence; center kept (W274 keep-center),
        # then re-acquires.
        def kind_fn(i):
            if 5000 <= i < 5500:
                return 0
            return 0 if i % 10 == 0 else 1
        centers, err = run_scenario(m, b, 24 | 2,
                                    lambda i: 94, 12000, kind_fn)
        print(f'stale bursts+silence: center ends '
              f'{centers[-1]}, err {err:.1f}')
        assert abs(centers[-1] - 94) <= 1
    print('PASS adaptive closed-loop drift/step/gain0/'
          'threshold/stale scenarios, U/center/TARGET bounded')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
