"""AUDIT391 axis253 + rf_sum253 exact differentials.

axis253: two attempts of (7f,0) bank, (5b,64) axis
write, readback 5b == 64; any write/read failure or
wrong readback retries once, then rc 0. Failure
injection at each call + wrong readback values.

rf_sum253: random halfword pairs incl. extremes;
result = ssat16(current + carried), stored halfword,
neighbour bytes untouched.
No firmware change.
"""
import os
import random
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))
sys.path.insert(0, str(LAB.parent.parent / 'bin' / 'source'))
os.environ['HYPERORCUS_STRICT_CBZ'] = '1'
import firmware87
from pair import Arm, S

WR = 0xE06DAE0
RD = 0xE06DB50
BUF = 0x23024100


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(391)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0xE0600000, 0x100000)
        for addr in (WR, RD):
            m.uc.mem_write(addr, bytes.fromhex('7047'))
        state = {}

        def wr(mach):
            state['seq'].append(('w', mach.reg('r0') & 0xFF,
                                 mach.reg('r1') & 0xFF))
            rc = 0 if state['n'] == state['fail'] else 1
            state['n'] += 1
            return rc

        def rd(mach):
            state['seq'].append(('r', mach.reg('r0') & 0xFF))
            rc = 0 if state['n'] == state['fail'] else 1
            state['n'] += 1
            mach.uc.mem_write(mach.reg('r1'),
                              bytes([state['readback']]))
            return rc

        m.stub(WR, effect=wr)
        m.stub(RD, effect=rd)
        attempt = [('w', 127, 0), ('w', 91, 64), ('r', 91)]
        for trial in range(10000):
            fail = rng.choice([None, 0, 1, 2, 3, 4, 5])
            readback = rng.choice([64, 64, 0, 63, 65, 255])
            state.update(seq=[], n=0, fail=fail,
                         readback=readback)
            rc = m.run(b.symbols['axis253'])
            # Model: attempt succeeds iff its 3 calls all
            # pass and readback == 64.
            want_seq, want_rc = [], 0
            for a in range(2):
                base = 3 * a
                for i, call in enumerate(attempt):
                    want_seq.append(call)
                    if fail == base + i:
                        break
                else:
                    if readback == 64:
                        want_rc = 1
                        break
                    continue
                # failed call: retry or give up
                continue
            assert state['seq'] == want_seq, (trial, fail,
                                              readback)
            assert rc == want_rc, (trial, fail, readback, rc)
        print('PASS 10000 axis253 attempts exact vs model')

        for trial in range(20000):
            cur = rng.choice([rng.randrange(-32768, 32768),
                              -32768, 32767, 0, -1, 1])
            carry = rng.choice([rng.randrange(-32768, 32768),
                                -32768, 32767, 0, -1, 1])
            m.uc.mem_write(BUF, struct.pack('<hhhH', carry,
                                            0x5A5A, cur, 0xA5A5))
            m.run(b.symbols['rf_sum253'], BUF + 4)
            got_carry, pad, got_cur, guard = struct.unpack(
                '<hhhH', m.uc.mem_read(BUF, 8))
            want = max(-32768, min(32767, cur + carry))
            assert got_cur == want, (trial, cur, carry, got_cur)
            assert got_carry == carry and pad == 0x5A5A and guard == 0xA5A5
        print('PASS 20000 rf_sum253 saturations exact vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
