"""W289 empty first-sample and probe XY zeroing.

Depth0 empty first sample and idle-probe sample store zero
XY; motion verbatim; spare/barrier inherited; dispatcher
routes inherited from W288; guard config-word dispatch
equivalent across modes. W288 contrast keeps stale XY.
"""
import hashlib
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from pair import Arm, S
from unicorn import UC_HOOK_CODE

HW = 0x23024000
PACKET = 0x2300D340


def sample_bytes(flags, x, y):
    return bytes([0x11, flags, 0xb7]) + struct.pack('<hh', x, y) + b'\0'


def main():
    b, im = firmware87.build(extended=289)
    b0, im0 = firmware87.build(extended=288)
    free = [(a, z - a) for a, z in b.pools if z > a]
    total, biggest = sum(n for _, n in free), max(n for _, n in free)
    assert (total, biggest) == (33, 8), (total, biggest, free)
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    addr = b.symbols['hw167_okcommon']
    ins = list(md.disasm(im.get(addr, 12), addr))
    assert ins[0].op_str == 'r2, #0x264', ins[0].op_str
    sample = HW + 0x200
    with Arm(im, layout=S.LAYOUT) as m, Arm(im0, layout=S.LAYOUT) as m0:
        for mm in (m, m0):
            for base in (0x5F9A3000, 0x5F938000, 0x5F9A1000,
                         0x5F9A5000, 0xE000E000, HW):
                try:
                    mm.uc.mem_map(base, 0x1000)
                except Exception:
                    pass

        def run(mm, bb, depth, flags, x, y, spare=(10, -5),
                spare_flags=0x80, legacy=0, gate=False, counter=7):
            mm.uc.mem_write(HW + 88, sample_bytes(0x80, 1, 2) + bytes(72))
            mm.uc.mem_write(HW + 104, bytes([depth]))
            mm.uc.mem_write(HW + 124, bytes(
                [200, 20 | (128 if gate else 0), 91, 1]))
            mm.uc.mem_write(HW + 128, sample_bytes(spare_flags, *spare))
            mm.uc.mem_write(HW + 136, struct.pack('<H', 41))
            mm.uc.mem_write(HW + 145, bytes([0]))
            mm.uc.mem_write(HW + 146, struct.pack('<H', counter))
            mm.uc.mem_write(HW + 160, bytes([legacy, 0]))
            mm.uc.mem_write(sample, sample_bytes(flags, x, y))
            mm.setreg('r4', HW); mm.setreg('r5', sample)
            mm.setreg('r6', depth)
            mm.run(bb.symbols['idle282'])
            first_xy = struct.unpack('<hh', mm.uc.mem_read(HW + 91, 4))
            spare_xy = struct.unpack('<hh', mm.uc.mem_read(HW + 131, 4))
            return (mm.byte(HW + 104), mm.byte(HW + 89), first_xy,
                    mm.byte(HW + 129), spare_xy,
                    struct.unpack('<H', mm.uc.mem_read(HW + 136, 2))[0],
                    mm.byte(HW + 145), mm.byte(sample + 1),
                    struct.unpack('<H', mm.uc.mem_read(HW + 146, 2))[0],
                    struct.unpack('<hh', mm.uc.mem_read(sample + 3, 4)))

        # Depth0 empty first sample: XY zeroed, flags preserved.
        assert run(m, b, 0, 0x00, 100, -100)[:3] == (1, 0, (0, 0))
        # Depth0 motion verbatim; lift without motion zeroed;
        # lift+motion is a motion sample, verbatim.
        assert run(m, b, 0, 0x80, 100, -100)[:3] == (1, 0x80, (100, -100))
        assert run(m, b, 0, 0x08, 100, -100)[:3] == (1, 0x08, (0, 0))
        assert run(m, b, 0, 0x88, 100, -100)[:3] == (1, 0x88, (100, -100))
        # Probe: motion bit set, sample XY zeroed, stored zero.
        got = run(m, b, 0, 0x00, 100, -100, legacy=0x10)
        assert got[:3] == (1, 0x80, (0, 0)) and got[7:] == (128, 8, (0, 0)), got
        # Probe default-off / gate: no motion bit, no count.
        assert run(m, b, 0, 0x00, 100, -100)[7:] == (0, 7, (100, -100))
        got = run(m, b, 0, 0x00, 100, -100, legacy=0x10, gate=True)
        assert got[7:] == (0, 7, (100, -100)) and got[2] == (0, 0), got
        # Spare zeroing, motion spare, lift drop, merge, barrier.
        assert run(m, b, 1, 0x00, 100, -100)[3:5] == (0, (0, 0))
        assert run(m, b, 1, 0x80, 100, -100)[3:5] == (0x80, (100, -100))
        assert run(m, b, 1, 0x88, 100, -100)[0] == 1
        assert run(m, b, 2, 0x80, 5, 7, spare=(0, 0),
                   spare_flags=0)[4:6] == ((5, 7), 42)
        assert run(m, b, 2, 0x00, 100, 100)[6] == 1
        # W288 contrast: first/probe stale XY stored verbatim.
        assert run(m0, b0, 0, 0x00, 100, -100)[2] == (100, -100)
        got = run(m0, b0, 0, 0x00, 100, -100, legacy=0x10)
        assert got[2] == (100, -100) and got[9] == (100, -100), got
        print('PASS producer: empty first/probe XY zero by '
              'construction, motion verbatim, spare/merge/'
              'barrier inherited, W288 stale contrast')

        # Dispatcher routes inherited (merged ok/reply entries).
        def route(mm, bb, page, kind):
            rev = {v: k for k, v in bb.symbols.items()}
            mm.uc.mem_write(PACKET, bytes(64))
            mm.uc.mem_write(HW, bytes(256))
            mm.put32(PACKET + 8, 1)
            mm.uc.mem_write(PACKET + 12, struct.pack('<H', 0x7F50 + page))
            mm.uc.mem_write(PACKET + 14, bytes([20, 91, 0, 0, 0]))
            frame = [0] * 8 + [0, S.LAYOUT.stop | 1]
            for i, v in enumerate(frame):
                mm.put32(S.LAYOUT.stack - 40 + 4 * i, v)
            mm.setreg('sp', S.LAYOUT.stack - 40)
            mm.setreg('r4', PACKET); mm.setreg('r5', kind)
            seen = []
            def hook(uc, addr, size, _):
                name = rev.get(addr & ~1)
                if name and (not seen or seen[-1] != name):
                    seen.append(name)
            h = mm.uc.hook_add(UC_HOOK_CODE, hook)
            mm.uc.emu_start(bb.symbols['hw167_b2'] | 1,
                            S.LAYOUT.stop, count=40000)
            mm.uc.hook_del(h)
            schema = struct.unpack('<H', mm.uc.mem_read(PACKET + 14, 2))[0]
            return seen, (mm.byte(PACKET), mm.byte(PACKET + 3)), schema
        for page, kind, want in ((4, 0x96, 'delivery264'),
                                 (8, 0x96, 'cfg_get8'),
                                 (8, 0x16, 'cfg_set8'),
                                 (9, 0x16, 'hw_sensor_reinit')):
            seen, reply, schema = route(m, b, page, kind)
            assert want in seen and schema == 0x264, (page, seen, schema)
            assert reply[0] == 160, (page, reply)
        seen, reply, schema = route(m, b, 3, 0x96)
        assert reply == (163, 0), (seen, reply)
        print(f'PASS dispatcher inherited, schema 0x0264, '
              f'pools {total}B/{biggest}B')
    for ext in (253, 269, 274, 276, 277, 278, 279, 280, 281, 282,
                283, 284, 285, 286, 287, 288):
        bb, _ = firmware87.build(extended=ext)
        tmp = LAB / f'.rebuild{ext}.hex'
        bb.write(tmp)
        got = hashlib.sha256(tmp.read_bytes()).hexdigest()
        want = hashlib.sha256(
            (LAB.parent / f'W{ext}-LAB' / f'W{ext}.hex').read_bytes()
        ).hexdigest()
        tmp.unlink()
        assert got == want, (ext, got, want)
        print(f'PASS historical W{ext} rebuild byte-identical {got[:12]}')


if __name__ == '__main__':
    main()
