"""AUDIT389 legacy_apply exact Unicorn differential.

Random legacy flags/high bytes (including malformed
values cfg_set8 would reject: idle bit, ds/dead pair
3, high>4) plus sensor-write failure injection at the
k-th call; compare write sequence and rc vs model:

- flags|high == 0: no writes, rc 1
- ds bits 1: dsfix table; 2: dsoff table; 0/3: none
- smooth bit5: smooth table
- dead bits: 1 -> (7f,6)(6b,0); 2/3 -> (7f,6)(6b,3f)
- high nonzero (apply does not range-check; load
  does): bank13 filter, then (7f,0)(47,1)
- restore (7f,7) only when flags|high nonzero
- first failed write stops, appends bank0 restore
  (7f,0), rc 0; r6 arg carries WR|1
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
from pair import Arm, S

WR = 0xE06DAE0
LEG = 0x230240A0
DSFIX = [(0x7F, 0), (0x4E, 3), (0x4F, 31), (0x51, 3), (0x52, 31)]
DSOFF = [(0x7F, 5), (0x44, 0x45)]
SMOOTH = [(0x7F, 12), (0x4D, 2), (0x7F, 24), (0x54, 2)]


def model(flags, high):
    if not (flags | high):
        return []
    seq = []
    ds = (flags >> 2) & 3
    if ds == 1:
        seq += DSFIX
    elif ds == 2:
        seq += DSOFF
    if flags & 0x20:
        seq += SMOOTH
    dead = (flags >> 6) & 3
    if dead:
        seq += [(0x7F, 6), (0x6B, 0x3F if dead >= 2 else 0)]
    if high:  # apply does not range-check; load does
        seq += [(0x7F, 13),
                (0x4F, (high - 1 + (127 if high > 1 else 0)) & 0xFF),
                (0x7F, 0), (0x47, 1)]
    seq += [(0x7F, 7)]
    return seq


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(389)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0xE0600000, 0x100000)
        m.uc.mem_write(WR, bytes.fromhex('7047'))  # bx lr
        for trial in range(20000):
            flags = rng.randrange(256)
            high = rng.choice([0, 1, 2, 3, 4, 5, 255])
            seq = model(flags, high)
            fail_at = rng.choice([None] + list(range(len(seq))))
            calls = {'n': 0, 'seq': []}

            def wr(mach, calls=calls, fail_at=fail_at):
                calls['seq'].append((mach.reg('r0') & 0xFF,
                                     mach.reg('r1') & 0xFF))
                rc = 0 if calls['n'] == fail_at else 1
                calls['n'] += 1
                return rc
            m.stub(WR, effect=wr)
            m.uc.mem_write(LEG, bytes([flags, high]))
            m.setreg('r6', WR | 1)
            rc = m.run(b.symbols['legacy_apply'])
            want_seq = seq if fail_at is None else \
                seq[:fail_at + 1] + [(0x7F, 0)]
            want_rc = 1 if fail_at is None else 0
            assert calls['seq'] == want_seq, (trial, flags, high,
                                              fail_at,
                                              calls['seq'],
                                              want_seq)
            assert rc == want_rc, (trial, flags, high, fail_at, rc)
    print('PASS 20000 legacy_apply invocations exact vs model '
          '(malformed flags + failure injection)')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
