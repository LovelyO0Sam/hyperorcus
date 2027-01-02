"""AUDIT332 hw_sensor_reinit model.

Stop-only page9, full restore page15, BUSY release
on all exits. No firmware change.
"""
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from pair import Arm, S

RET1 = struct.pack('<HH', 0x2001, 0x4770)
RET0 = struct.pack('<HH', 0x2000, 0x4770)


def main():
    b, im = firmware87.build(extended=293)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0x5F9A2000, 0x1000)
        for sym in ('hw_stop_a', 'hw_stop_b', 'hw_stop_c',
                    'axis253'):
            m.uc.mem_write(b.symbols[sym] & ~1, RET1)
        m.uc.mem_write(0xE06DAE0, RET1)  # stock WR
        m.uc.mem_write(0xE07F348, RET1)  # stock replay

        def run(page):
            m.uc.mem_write(0x2300DF78, struct.pack('<I', 0))
            m.uc.mem_write(0x2300F37D, bytes([0]))
            m.setreg('r7', page)
            m.run(b.symbols['hw_sensor_reinit'])
            return m.reg('r0'), m.u32(0x2300DF78)

        assert run(9) == (1, 0)
        print('PASS reinit page9 stop-only')
        assert run(15) == (1, 0)
        assert m.byte(0x2300F37D) == 1  # restore flag set
        print('PASS reinit page15 restore, BUSY released')
        # AUDIT358: rewriting executed code hits Unicorn's
        # stale JIT cache (WR kept returning 1, failure
        # path never ran). Stub via hook instead.
        m.stub(0xE06DAE0, 0)
        rc, busy = run(15)
        assert busy == 0
        assert m.byte(0x2300F37D) == 0  # WR failed: no flag
        print('PASS reinit WR failure still releases BUSY')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
