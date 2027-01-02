"""AUDIT399 hw_sync_enter exact differential.

Gates: occupied df78!=0 -> rc 0x16 no writes;
pending profile (df78+628) / busy (df78-160) /
descriptor words zero -> rc 0x13, gate released.
Else sync table writes with gate280 U selection at
0x42 entry (config word HW+124: adaptive bit ->
seed U, gate-only -> 91, else table 0x19), axis,
bank7, legacy_apply; first table write failure ->
rc 0x12; later failure -> restore bank0 + replay:
rc 0x14, restore failure rc 0x15. Gate df78 held
1 during, released 0 on failure, held 1 on success.
Failure injection at every WR call.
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

HW = 0x23024000
WR = 0xE06DAE0
REPLAY = 0xE07F348
DF78 = 0x2300DF78
TABLE = [(0x7F, 6), (0x53, 1), (0x62, 1), (0x6D, 0x8F),
         (0x6E, 0x70), (0x7F, 7), (0x42, None), (0x7F, 0),
         (0x7F, 7), (0x40, 0x40)]


def u_value(cfg):
    # cfg bytes: 124 watchdog,125 phase|gate,126 period|
    # adaptive,127 gain|run. gate280: adaptive -> seed
    # (period&0x7f... ubfx r2,r3,#24,#7 of word<<8),
    # gate-only -> 91, else table value.
    phase, period = (cfg >> 8) & 0xFF, (cfg >> 16) & 0xFF
    if period & 0x80:
        return period & 0x7F
    if phase & 0x80:
        return 91
    return 0x19


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(399)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0xE0600000, 0x100000)
        for addr in (WR, REPLAY):
            m.uc.mem_write(addr, bytes.fromhex('7047'))
        state = {}

        def wr(mach):
            state['seq'].append(('wr', mach.reg('r0') & 0xFF,
                                 mach.reg('r1') & 0xFF,
                                 mach.u32(DF78)))
            rc = 0 if state['n'] == state['fail'] else 1
            state['n'] += 1
            return rc

        def recorder(name, rc):
            def effect(mach):
                state['seq'].append((name, mach.u32(DF78)))
                return rc
            return effect

        m.stub(WR, effect=wr)
        m.stub(REPLAY, effect=recorder('replay', 1))
        for trial in range(12000):
            occupied = rng.choice([0, 0, 0, 1])
            pending = rng.choice([0, 0, 0, 1])
            busy = rng.choice([0, 0, 0, 1])
            desc = [rng.choice([0, 1]) for _ in range(2)]
            cfg = rng.randrange(1 << 32)
            fail = rng.choice([None] + list(range(14)))
            axis_rc = rng.choice([0, 1])
            legacy_rc = rng.choice([0, 1])
            replay_rc = rng.choice([0, 1])
            state.update(seq=[], n=0, fail=fail)
            m.stub(b.symbols['axis253'] & ~1,
                   effect=recorder('axis', axis_rc))
            m.stub(b.symbols['legacy_apply'] & ~1,
                   effect=recorder('legacy', legacy_rc))
            m.stub(REPLAY, effect=recorder('replay', replay_rc))
            m.uc.mem_write(HW, bytes(256))
            m.put32(HW + 124, cfg)
            m.put32(DF78, occupied)
            m.uc.mem_write(DF78 + 628, bytes([pending]))
            m.put32(DF78 - 160, busy)
            m.put32(0x2300BB80, desc[0])
            m.put32(0x2300BB84, desc[1])
            m.setreg('r4', HW)
            rc = m.run(b.symbols['hw_sync_enter'])
            # Model.
            table = [(a, u_value(cfg) if v is None else v)
                     for a, v in TABLE]
            want_seq = []
            if occupied:
                want_rc, want_gate = 0x16, occupied
            elif pending or busy or not desc[0] or not desc[1]:
                want_rc, want_gate = 0x13, 0
            else:
                want_gate = 0
                # WR calls: table, bank7 after axis; fail
                # index counts WR calls only.
                calls = []
                for i, (a, v) in enumerate(table):
                    calls.append(('wr', a, v, 1))
                # Simulate.
                n = 0
                failed_at = None
                for i, call in enumerate(calls):
                    want_seq.append(call)
                    if fail == n:
                        failed_at = i
                        break
                    n += 1
                if failed_at is not None:
                    if failed_at == 0:
                        want_rc = 0x12
                    else:
                        want_seq.append(('wr', 127, 0, 1))
                        if fail == n + 1:
                            want_rc = 0x15
                        else:
                            want_seq.append(('replay', 1))
                            want_rc = 0x14 if replay_rc else 0x15
                else:
                    want_seq.append(('axis', 1))
                    if not axis_rc:
                        want_seq.append(('wr', 127, 0, 1))
                        n += 1
                        if fail == n - 1:
                            want_rc = 0x15
                        else:
                            want_seq.append(('replay', 1))
                            want_rc = 0x14 if replay_rc else 0x15
                    else:
                        want_seq.append(('wr', 127, 7, 1))
                        if fail == n:
                            want_seq.append(('wr', 127, 0, 1))
                            want_rc = 0x15 if fail == n + 1 \
                                else (0x14 if replay_rc
                                      else 0x15)
                            if fail != n + 1:
                                want_seq.append(('replay', 1))
                        else:
                            n += 1
                            want_seq.append(('legacy', 1))
                            if not legacy_rc:
                                want_seq.append(
                                    ('wr', 127, 0, 1))
                                if fail == n:
                                    want_rc = 0x15
                                else:
                                    want_seq.append(
                                        ('replay', 1))
                                    want_rc = 0x14 if replay_rc \
                                        else 0x15
                            else:
                                want_rc = 1
                                want_gate = 1  # BUSY held
            assert state['seq'] == want_seq, (trial, occupied,
                                              pending, busy,
                                              desc, hex(cfg),
                                              fail, axis_rc,
                                              legacy_rc,
                                              replay_rc,
                                              state['seq'],
                                              want_seq)
            assert rc == want_rc, (trial, rc, want_rc)
            assert m.u32(DF78) == want_gate, trial
    print('PASS 12000 hw_sync_enter invocations exact '
          'vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
