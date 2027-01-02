"""AUDIT395 hw_sensor_reinit exact differential.

Selector in r7; stop_a/b/c, sensor WR, factory
replay and axis stubbed with random rcs:
- stop_a rc0: return 0 immediately
- stop_b rc!=0, or rc0 with selector==9: selector 9
  returns 1 without stop_c; else restore path
- restore: stop_c, BUSY gate df78=1, WR (7f,0)
  retry up to 8, replay, axis, orientation byte=1;
  end df78=0, TIMER2[0]=1
Call sequence, gate writes and rc vs model.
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
from unicorn import UC_HOOK_MEM_WRITE

WR = 0xE06DAE0
REPLAY = 0xE07F348
DF78 = 0x2300DF78
ORIENT = 0x2300F37D
TIMER2 = 0x5F9A2000


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(395)
    writes = []
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0xE0600000, 0x100000)
        m.uc.mem_map(TIMER2, 0x1000)
        for addr in (WR, REPLAY):
            m.uc.mem_write(addr, bytes.fromhex('7047'))

        def hook(uc, access, addr, size, value, data):
            if addr in (DF78, ORIENT, TIMER2):
                writes.append((addr, value & 0xFF))
        m.uc.hook_add(UC_HOOK_MEM_WRITE, hook)
        state = {}

        def recorder(name, rc):
            def effect(mach):
                state['seq'].append(name)
                return rc
            return effect

        def wr(mach):
            state['seq'].append(('wr', mach.reg('r0') & 0xFF,
                                 mach.reg('r1') & 0xFF))
            rc = 0 if state['wr_n'] < state['wr_fail'] else 1
            state['wr_n'] += 1
            return rc

        for trial in range(10000):
            selector = rng.choice([0, 9, 9, 10, 255])
            stop_a = rng.choice([0, 1])
            stop_b = rng.choice([0, 1])
            wr_fail = rng.choice([0, 1, 7, 8, 20])
            replay = rng.choice([0, 1])
            axis = rng.choice([0, 1])
            state.update(seq=[], wr_n=0, wr_fail=wr_fail)
            m.stub(b.symbols['hw_stop_a'] & ~1,
                   effect=recorder('stop_a', stop_a))
            m.stub(b.symbols['hw_stop_b'] & ~1,
                   effect=recorder('stop_b', stop_b))
            m.stub(b.symbols['hw_stop_c'] & ~1,
                   effect=recorder('stop_c', 1))
            m.stub(b.symbols['axis253'] & ~1,
                   effect=recorder('axis', axis))
            m.stub(WR, effect=wr)
            m.stub(REPLAY, effect=recorder('replay', replay))
            m.uc.mem_write(ORIENT, b'\xEE')
            writes.clear()
            m.setreg('r7', selector)
            rc = m.run(b.symbols['hw_sensor_reinit'])
            want_seq, want_writes = ['stop_a'], []
            if not stop_a:
                want_rc = 0
            else:
                want_seq.append('stop_b')
                if not stop_b and selector == 9:
                    want_rc = 1
                else:
                    want_seq.append('stop_c')
                    want_writes.append((DF78, 1))
                    tries = min(wr_fail + 1, 8)
                    want_seq += [('wr', 127, 0)] * tries
                    if wr_fail < 8:
                        want_seq.append('replay')
                        if replay:
                            want_seq.append('axis')
                            if axis:
                                want_writes.append((ORIENT, 1))
                    want_writes += [(DF78, 0), (TIMER2, 1)]
                    # rc passes through last failure (0) or
                    # the orientation movs r0,#1.
                    want_rc = 1 if (wr_fail < 8 and replay
                                    and axis) else 0
            assert state['seq'] == want_seq, (trial, selector,
                                              stop_a, stop_b,
                                              wr_fail, replay,
                                              axis)
            assert writes == want_writes, (trial, writes)
            assert rc == want_rc, (trial, rc, want_rc)
    print('PASS 10000 hw_sensor_reinit invocations exact '
          'vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
