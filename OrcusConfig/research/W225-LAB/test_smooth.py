"""W225 offline regression: private page 8 flags bits 5-6 set-down smoothing mode."""
from test210 import *


def setpkt8(payload, magic=0x7f58, nonce=0x12345678):
    assert len(payload) <= 50
    return bytes([0, 0, 0, 8, 1, 0x16, 0, 0x7a]) + struct.pack('<IH', nonce, magic) + bytes(payload) + bytes(50 - len(payload))


def words(m, page=8):
    r = call(m, getpkt(page))
    assert r[0] == 0xa0, r[0]
    return struct.unpack('<12I', r[16:64])


def page8(b, im):
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m)
        w = words(m)
        assert w[0] == 0 and w[1] == 8000 and w[2] == 40000, w
        # flags: forceFPS | downshift fix | smoothing mode 1 (bit5), fps id 7
        r = call(m, setpkt8([0x02 | 0x04 | 0x20, 7]))
        assert r[0] == 0xa0 and r[3] == 10
        assert m.byte(HW + 0x7d) == 0x26 and m.byte(HW + 0x7e) == 7
        w = words(m)
        assert w[0] == 0x26 | (7 << 8) and w[1] == 15000 and w[2] == 40000, w
        # rejects: smoothing 2/3, bit7, downshift 3, fps 13
        for bad in ([0x40, 0], [0x60, 0], [0x80, 0], [0x0c, 0], [0x00, 13]):
            assert call(m, setpkt8(bad))[0] == 0xa3, bad
        assert m.byte(HW + 0x7d) == 0x26 and m.byte(HW + 0x7e) == 7
        # stock mode clears the smoothing bits
        assert call(m, setpkt8([0x04, 0]))[0] == 0xa0
        assert m.byte(HW + 0x7d) == 0x04 and m.byte(HW + 0x7e) == 0
    return 6


def stock_apply(b, im):
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m, 0x07)
        fs = m.fake_sensor
        fs.regs[(0x0c, 0x4d)] = 0x90
        fs.regs[(0x18, 0x54)] = 0x90
        assert call(m, setpkt(0x7f5a))[0] == 0xa0
        assert fs.regs[(0x0c, 0x4d)] == 0x90 and fs.regs[(0x18, 0x54)] == 0x90
        assert not any(reg == 0x4d or reg == 0x54 for reg, _ in fs.writes)
        assert fs.bank == 7 and m.byte(HW) == 3
    return 1


def smooth_apply(b, im):
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m, 0x07)
        fs = m.fake_sensor
        fs.regs[(0x0c, 0x4d)] = 0x90
        fs.regs[(0x18, 0x54)] = 0x90
        assert call(m, setpkt8([0x20, 0]))[0] == 0xa0
        r = call(m, setpkt(0x7f5a))
        assert r[0] == 0xa0 and r[3] == 10 and m.byte(HW) == 3
        assert fs.regs[(0x0c, 0x4d)] == 2 and fs.regs[(0x18, 0x54)] == 2
        # writes: bank 0x0c, 4d=2, bank 0x18, 54=2, restore bank 7
        assert fs.writes[-6:] == [(0x7f, 0x0c), (0x4d, 2), (0x7f, 0x18), (0x54, 2), (0x7f, 7), (0x40, 0x40)] or \
            fs.writes[-5:] == [(0x7f, 0x0c), (0x4d, 2), (0x7f, 0x18), (0x54, 2), (0x7f, 7)], fs.writes
        assert fs.bank == 7
        # both registers were read back after each write (bank 0x0c/0x18)
        assert (0x0c, 0x4d, 2) in fs.reads and (0x18, 0x54, 2) in fs.reads, fs.reads
    return 2


def combined_apply(b, im):
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m, 0x07)
        fs = m.fake_sensor
        fs.regs[(0x0c, 0x4d)] = 0x90
        fs.regs[(0x18, 0x54)] = 0x90
        # forceFPS (15000) + downshift fix (mode 1) + smoothing mode 1
        assert call(m, setpkt8([0x02 | 0x04 | 0x20, 7]))[0] == 0xa0
        assert call(m, setpkt(0x7f5a))[0] == 0xa0 and m.byte(HW) == 3
        assert fs.regs[(0x0c, 0x4d)] == 2 and fs.regs[(0x18, 0x54)] == 2
        # downshift fix registers and fps timing written before smoothing
        assert fs.regs[(0, 0x4e)] == 3 and fs.regs[(0, 0x4f)] == 0x1f
        assert fs.regs[(0, 0x51)] == 3 and fs.regs[(0, 0x52)] == 0x1f
        assert fs.regs[(6, 0x53)] == 2 and fs.regs[(6, 0x62)] == 2
        assert fs.regs[(7, 0x42)] == 27 and fs.regs[(7, 0x40)] == 0x40
        assert fs.bank == 7
    return 3


def smooth_fail(b, im):
    # Wrong readback value: arm must reject and roll back to stock replay.
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m, 0x07)
        fs = m.fake_sensor
        fs.regs[(0x0c, 0x4d)] = 0x90
        replays = []
        m.stub(0xe07f348, effect=lambda c: replays.append(1) or 1)

        def rd_bad(c):
            assert c.reg('sp') % 8 == 0
            reg = c.reg('r0')
            ptr = c.reg('r1')
            v = 0x90 if reg == 0x4d else fs.rd(reg)
            m.uc.mem_write(ptr, bytes([v & 0xff]))
            return 1

        m.stub(0xe06db50, effect=rd_bad)
        assert call(m, setpkt8([0x20, 0]))[0] == 0xa0
        r = call(m, setpkt(0x7f5a))
        assert r[0] == 0xa3 and m.byte(HW) == 0 and m.byte(HW + 3) == 0x14
        assert fs.bank == 0 and replays == [1], (fs.bank, replays)
    # Write failure at the smoothing register write.
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m, 0x07)
        fs = m.fake_sensor
        replays = []

        def write(c):
            assert c.reg('sp') % 8 == 0
            reg, val = c.reg('r0'), c.reg('r1')
            if reg == 0x4d:
                return 0
            return fs.wr(c)

        m.stub(0xe06dae0, effect=write)
        m.stub(0xe07f348, effect=lambda c: replays.append(1) or 1)
        assert call(m, setpkt8([0x20, 0]))[0] == 0xa0
        r = call(m, setpkt(0x7f5a))
        assert r[0] == 0xa3 and m.byte(HW) == 0 and m.byte(HW + 3) == 0x14
        assert fs.bank == 0 and replays == [1]
    return 2


if __name__ == '__main__':
    b, im = build()
    assert im.u32(0xe067000 + 4 * (16 + 421)) == (b.symbols['hw_isr'] | 1)
    res = dict(page8=page8(b, im), stock_apply=stock_apply(b, im), smooth_apply=smooth_apply(b, im),
               combined_apply=combined_apply(b, im), smooth_fail=smooth_fail(b, im))
    Path('test_smooth.json').write_text(json.dumps(res, indent=2))
    print('PASS page 8 smoothing mode, arm-time write/readback, combined flags, rollback', res)
