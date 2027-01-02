"""W257: SPI END keeps the stock priority on the RF transport, 0x20 only wired."""
from fixture257 import *


def main():
    b, im = B.build()
    cases = 0
    for old in (0x80, 0x60, 0xE0):
        for rf in (0, 1):
            with Arm(im, layout=S.LAYOUT) as m:
                init_hw(m)
                m.stub(0xe07ef18, value=0)
                m.uc.mem_write(e1.TRANSPORT, bytes([rf]))
                m.uc.mem_write(0x2300e707, bytes([rf]))
                m.uc.mem_write(0xe000e5a5, bytes([old]))
                # arm exactly like the driver does: 20 us, U 91, gain 2, run 24
                data = bytes([128 | 20, 128 + 91, 2 | 24, 0, 0])
                if rf:
                    assert remote(m, 8, True, data, 16)[0] == 160
                    assert remote(m, 10, True)[0] == 160
                else:
                    cfg = bytearray(setpkt(0x7f58))
                    cfg[14:19] = data
                    assert call(m, bytes(cfg))[0] == 160 and call(m, setpkt(0x7f5a))[0] == 160
                want = old if rf else 0x20
                assert m.byte(0xe000e5a5) == want, (old, rf, m.byte(0xe000e5a5))
                assert (m.byte(HW + 0x69) & 0xe0) == (old & 0xe0)
                assert (m.byte(HW + 0x69) & 7) == rf
                assert m.byte(HW) == 3
                # The scheduler still runs on both transports.
                assert cycle(m, b, 164)[0] in range(80, 106)
                if rf:
                    assert remote(m, 9, True)[0] == 160
                else:
                    assert call(m, setpkt(0x7f59))[0] == 160
                assert m.byte(0xe000e5a5) == old, (old, rf, m.byte(0xe000e5a5))
                cases += 1
    print('PASS', cases, 'wireless stock priority / wired 0x20 arm and restore cases')


if __name__ == '__main__':
    main()
