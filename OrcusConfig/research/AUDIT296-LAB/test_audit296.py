"""AUDIT296 cold boot, arm epoch, stop, mode-switch
guards. No firmware change (W292)."""
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from pair import Arm, S

HW = 0x23024000
MAGIC = 0x57313637


def map_all(m):
    for base, size in ((0x5F900000, 0x100000),
                       (0x2FC0E000, 0x10000),
                       (0xE000E000, 0x10000)):
        try:
            m.uc.mem_map(base, size)
        except Exception:
            pass


def main():
    b, im = firmware87.build(extended=292)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (37, 8)
    with Arm(im, layout=S.LAYOUT) as m:
        map_all(m)
        # Stub stock init + legacy_load (NVM read).
        m.uc.mem_write(0xE0745E4, struct.pack('<H', 0x4770))
        m.uc.mem_write(b.symbols['legacy_load'] & ~1,
                       struct.pack('<H', 0x4770))
        # Cold boot: garbage RAM, selector 2 initializes.
        for sel in range(6):
            m.uc.mem_write(HW, bytes([0xA5]) * 256)
            m.run(b.symbols['hw_init'], sel)
            if sel == 2:
                nz = {i for i, v in enumerate(
                    m.uc.mem_read(HW, 208)) if v}
                assert nz == {48, 49, 50, 51, 125, 126, 127}, nz
                assert m.u32(HW + 48) == MAGIC
                # INIT config: phase20 period90 gain1, gate/
                # adaptive off, watchdog 0. Legacy zeroed
                # before legacy_load stub.
                assert m.u32(HW + 124) == 0x015A1400
                assert m.byte(HW) == 0
            else:
                # Other selectors leave state untouched; the
                # stock init call is the only effect. Warm
                # paths therefore rely on selector-2 having
                # run at cold boot (hardware residual).
                assert m.byte(HW) == 0xA5
        print('PASS cold boot selector2: 208B zeroed, magic, '
              'INIT config phase20/U90/gain1, mode0')
        # arm_a mode guard: any nonzero mode rejects.
        for mode in (1, 2, 3, 4, 255):
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(HW + 48, struct.pack('<I', MAGIC))
            m.uc.mem_write(HW, bytes([mode]))
            m.run(b.symbols['hw_arm_a'])
            assert m.reg('r0') == 0 and m.byte(HW + 3) == 1, mode
        # Bad magic rejects even at mode 0.
        m.uc.mem_write(HW, bytes(256))
        m.run(b.symbols['hw_arm_a'])
        assert m.reg('r0') == 0 and m.byte(HW + 3) == 1
        print('PASS arm_a rejects nonzero mode / bad magic '
              '(mode-switch race guard)')
        # arm_b epoch reset on garbage state.
        m.uc.mem_write(HW, bytes([0xA5]) * 256)
        m.uc.mem_write(HW + 48, struct.pack('<I', MAGIC))
        m.uc.mem_write(HW + 124, struct.pack('<I', 0x1ADA9407))
        m.uc.mem_write(HW + 160, struct.pack('<H', 0x0310))
        m.uc.mem_write(0x2300E707, bytes([1]))
        m.uc.mem_write(0xE000E5A5, bytes([0x60]))
        m.run(b.symbols['hw_arm_b'])
        assert m.reg('r0') == 1 and m.byte(HW) == 3
        assert m.byte(HW + 1) == 0  # phase
        # Config preserved except watchdog byte zeroed;
        # legacy preserved; IPR421=0x20, saved 0x60|transport.
        assert m.u32(HW + 124) == 0x1ADA9400
        assert struct.unpack('<H', m.uc.mem_read(
            HW + 160, 2))[0] == 0x0310
        assert m.byte(0xE000E5A5) == 0x20
        assert m.byte(HW + 0x69) == 0x61
        # Epoch counters zero: reads/decode/close/release/
        # skip/merge/recovery/pending/reason/stall/barrier/
        # probe/buckets/depth/lift.
        for off, size in ((4, 4), (52, 4), (76, 4), (82, 2),
                          (96, 4), (104, 1), (106, 2),
                          (116, 4), (136, 4), (142, 2),
                          (144, 8)):
            assert m.uc.mem_read(HW + off, size) == bytes(size), off
        # Documented survivors: TARGET HW+112 (learned
        # center carried across arm), spare sample
        # HW+128..135 (depth0 overwrites before merge),
        # drain counter HW+140 (delta-masked sampling),
        # channel/status/publisher HW+2/+3/+16 (arm_a).
        print('PASS arm_b epoch: counters zero, config/legacy '
              'preserved, IPR421 saved+set; survivors '
              'TARGET/spare/drain documented')
        # stop_c: mode/phase zero, diag wiped, primask kept.
        m.uc.mem_write(HW, bytes([0xA5]) * 256)
        m.run(b.symbols['hw_stop_c'])
        assert m.reg('r0') == 1
        assert m.byte(HW) == 0 and m.byte(HW + 1) == 0
        assert m.uc.mem_read(HW + 56, 29) == bytes(29)
        print('PASS stop_c: mode0, diag HW+56..84 wiped')
    print('pools 37B/8B unchanged')


if __name__ == '__main__':
    main()
