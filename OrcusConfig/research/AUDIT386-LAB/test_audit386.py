"""AUDIT386 hw_start gate-sequence exact differential.

Random TICKS/DIVIDER bytes and arm_a/arm_a2/arm_b
return codes (stub recorders); compare call sequence
and exit rc against a model:

- TICKS != 8 or DIVIDER != 1: rc 0, no arm calls
- arm_a rc 0: stop, rc 0; arm_a2 rc 0: stop, rc 0
- else arm_b called, its rc passes through
No firmware change.
"""
import os
import random
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))
sys.path.insert(0, str(LAB.parent.parent / 'bin' / 'source'))
os.environ['HYPERORCUS_STRICT_CBZ'] = '1'
import firmware87
from pair import Arm, S, M


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(386)
    with Arm(im, layout=S.LAYOUT) as m:
        names = {}
        for sym in ('hw_arm_a', 'hw_arm_a2', 'hw_arm_b'):
            addr = b.symbols[sym] & ~1
            names[addr] = sym
            m.stub(addr, 0)
        for trial in range(20000):
            ticks = rng.choice([0, 7, 8, 8, 9, 255])
            divider = rng.choice([0, 1, 1, 2, 255])
            rcs = {sym: rng.choice([0, 1, 2])
                   for sym in names.values()}
            for addr, sym in names.items():
                m.stub(addr, rcs[sym])
            m.uc.mem_write(M.TICKS, bytes([ticks]))
            m.uc.mem_write(M.DIVIDER, bytes([divider]))
            want_calls, want_rc = [], 0
            if ticks == 8 and divider == 1:
                want_calls.append('hw_arm_a')
                if rcs['hw_arm_a']:
                    want_calls.append('hw_arm_a2')
                    if rcs['hw_arm_a2']:
                        want_calls.append('hw_arm_b')
                        want_rc = rcs['hw_arm_b']
            m.calls.clear()
            rc = m.run(b.symbols['hw_start'])
            got_calls = [names[a] for a, _, _ in m.calls
                         if a in names]
            assert got_calls == want_calls, (trial, ticks,
                                             divider, rcs)
            assert rc == want_rc, (trial, rc, want_rc)
    print('PASS 20000 hw_start gate sequences exact vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
