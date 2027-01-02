"""W282 Continuous Idle Stream probe: model + Unicorn verification.

Default-off probe: LegacyFlags bit4 enables zero-delta
motion-flagged empty samples in continuous mode only, queue
depth 0 only, counted at HW+146. Motion/lift/gate/depth>0
samples are untouched. Receiver forwarding is not verified.
"""
import hashlib
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
import recipe282
from pair import Arm, S
from unicorn import UC_HOOK_MEM_WRITE

HW = 0x23024000
TIMER = 0x5F9A3000


def model():
    cases = [
        # depth, gate, flags, byte1, want
        (0, False, 0x10, 0x00, True),    # enabled empty continuous
        (0, False, 0x00, 0x00, False),   # default off
        (0, True, 0x10, 0x00, False),    # gate/adaptive
        (0, False, 0x10, 0x80, False),   # motion
        (0, False, 0x10, 0x08, False),   # lift
        (0, False, 0x10, 0x88, False),   # motion+lift
        (1, False, 0x10, 0x00, False),   # queue nonempty
        (2, False, 0x10, 0x00, False),   # merge depth
        (0, False, 0x1c, 0x00, True),    # other legacy bits coexist
    ]
    for depth, gate, flags, byte1, want in cases:
        assert recipe282.should_probe(depth, gate, flags, byte1) is want
    print('PASS model: probe only continuous+enabled+empty+depth0')


def firmware():
    b, im = firmware87.build(extended=282)
    free = [(a, z - a) for a, z in b.pools if z > a]
    total, biggest = sum(n for _, n in free), max(n for _, n in free)
    print(f'pools total {total} max contiguous {biggest} '
          f'{[(hex(a), n) for a, n in free]}')
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    addr = b.symbols['hw167_okcommon']
    ins = list(Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
               .disasm(im.get(addr, 12), addr))
    assert ins[0].mnemonic == 'movw' and ins[0].op_str == 'r2, #0x25d'

    b0, im0 = firmware87.build(extended=281)
    with Arm(im, layout=S.LAYOUT) as m, Arm(im0, layout=S.LAYOUT) as m0:
        for mm in (m, m0):
            for base in (TIMER, 0x5F938000, 0x5F9A1000, 0x5F9A5000,
                         0xE000E000):
                mm.uc.mem_map(base, 0x1000)

        sample = HW + 0x200

        def producer(depth=0, gate=False, flags=0x10, byte1=0x00,
                     counter=41):
            m.uc.mem_write(HW + 88, bytes(48))
            m.uc.mem_write(HW + 104, bytes([depth]))
            m.uc.mem_write(HW + 124, bytes([0, 128 if gate else 20,
                                            91, 0]))
            m.uc.mem_write(HW + 146, struct.pack('<H', counter))
            m.uc.mem_write(HW + 160, bytes([flags, 0]))
            # Valid empty/motion/lift sample, XY = 0.
            m.uc.mem_write(sample, bytes([0x11, byte1, 0xb7, 0, 0,
                                          0, 0, 0]))
            m.setreg('r4', HW)
            m.setreg('r5', sample)
            m.setreg('r6', depth)
            m.run(b.symbols['idle282'])
            return (m.byte(sample + 1), m.byte(HW + 89),
                    m.byte(HW + 104),
                    struct.unpack('<H', m.uc.mem_read(HW + 146, 2))[0])

        # Enabled continuous empty: motion bit set before copy,
        # queued sample carries it, counter increments, depth 1.
        assert producer() == (0x80, 0x80, 1, 42)
        # Default off / gate / motion / lift: untouched, no count.
        assert producer(flags=0x00) == (0x00, 0x00, 1, 41)
        assert producer(gate=True) == (0x00, 0x00, 1, 41)
        assert producer(byte1=0x80) == (0x80, 0x80, 1, 41)
        assert producer(byte1=0x08) == (0x08, 0x08, 1, 41)
        # Queue nonempty: spare/merge paths untouched, no count.
        got = producer(depth=1)
        assert got[0] == 0x00 and got[2] == 2 and got[3] == 41
        assert m.byte(HW + 129) == 0x00  # spare byte1 unmodified
        got = producer(depth=2)
        assert got[0] == 0x00 and got[3] == 41
        # Counter wraps as u16 (driver uses delta).
        assert producer(counter=65535)[3] == 0
        print('PASS producer: probe sets motion bit + counts only '
              'continuous enabled empty depth0; motion/lift/gate/'
              'depth>0 untouched; counter wraps')

        # cfg_set legacy validation: bit4 accepted on W282,
        # bits0/1 still rejected; W281 rejects bit4.
        packet = 0x2300D340

        def cfg_set(mm, bb, flags):
            mm.uc.mem_write(HW, bytes(200))
            mm.uc.mem_write(HW + 160, struct.pack('<H', flags))
            mm.uc.mem_write(packet, bytes(64))
            mm.uc.mem_write(packet + 14, bytes([20, 91, 0, flags, 0]))
            mm.setreg('r4', packet)
            return mm.run(bb.symbols['cfg_set8'])

        assert cfg_set(m, b, 0x10) == 1
        assert m.byte(HW + 160) == 0x10
        assert cfg_set(m, b, 0x01) == 0
        assert cfg_set(m, b, 0x02) == 0
        assert cfg_set(m0, b0, 0x10) == 0
        print('PASS cfg_set: bit4 accepted W282 only, bits0/1 '
              'rejected, W281 rejects bit4')

        # Delivery page4 word6 = stall/reserved/probe counter,
        # word7 buckets and word8/9 unchanged from W281.
        m.uc.mem_write(HW + 136, struct.pack('<HH', 111, 222))
        m.uc.mem_write(HW + 140, struct.pack('<HH', 333, 1))
        m.uc.mem_write(HW + 144, bytes([9, 0]) +
                       struct.pack('<H', 1234))
        m.uc.mem_write(HW + 148, bytes([5, 6, 7, 8]))
        m.setreg('r4', packet)
        m.run(b.symbols['delivery264'])
        assert m.u32(packet + 16 + 24) == (1234 << 16) | 9
        assert m.u32(packet + 16 + 28) == 0x08070605
        assert m.u32(packet + 16 + 32) == (222 << 16) | 111
        assert m.u32(packet + 16 + 36) == (1 << 16) | 333
        print('PASS delivery: page4 word6 probe counter, '
              'word7/8/9 intact')

        # Reclaim equivalence: motion_hard full-table loop writes
        # the same peripheral sequence as W281.
        def hard_writes(mm, bb):
            writes = []

            def hook(uc, access, address, size, value, _):
                if address >= 0x5F900000 or address >= 0xE000E000:
                    writes.append((address, size, value))
            mm.add_hook(UC_HOOK_MEM_WRITE, hook)
            mm.stub(0xE08047E, 0)
            mm.stub(0xE0804DA, 0)
            mm.setreg('r6', HW + 0x100)
            mm.setreg('r4', HW + 0x104)
            assert mm.run(bb.symbols['motion_hard']) == 1
            return writes

        w_new, w_old = hard_writes(m, b), hard_writes(m0, b0)
        assert w_new == w_old, (w_new, w_old)
        print(f'PASS reclaim: motion_hard write sequence identical '
              f'({len(w_new)} peripheral writes)')

        # Dispatcher split routes as W281 (body3 reject, feed-arm
        # failure, GET page4, cfg-get page8).
        disp = []
        for word8, magic, kind, length, entry in (
                (0, 0x7F5A, 0x16, 0, 'hw167_b2'),
                (1, 0x7F5A, 0x16, 0, 'hw167_b2'),
                (1, 0x7F58, 0x96, 0x800, 'hw167_body'),
                (1, 0x7F58, 0x96, 0x1000, 'hw167_body')):
            m.uc.mem_write(packet, bytes(64))
            m.put32(packet + 8, word8)
            m.uc.mem_write(packet + 2, struct.pack('<H', length))
            m.uc.mem_write(packet + 12, struct.pack('<H', magic))
            m.uc.mem_write(packet + 14, struct.pack('<H', 4))
            m.uc.mem_write(0x2300E1EF, b'\x00')
            frame = [0] * 8 + [0, S.LAYOUT.stop | 1]
            for i, v in enumerate(frame):
                m.put32(S.LAYOUT.stack - 40 + 4 * i, v)
            m.setreg('sp', S.LAYOUT.stack - 40)
            m.setreg('r4', packet)
            m.setreg('r5', kind)
            m.uc.emu_start(b.symbols[entry] | 1,
                           S.LAYOUT.stop, count=40000)
            disp.append((m.byte(packet + 3), m.byte(packet),
                         m.reg('pc') == S.LAYOUT.stop))
        assert disp[0] == (0, 163, True), disp
        assert disp[1] == (0, 163, True), disp
        assert disp[2][2] and disp[3][2], disp
        print(f'PASS dispatcher split routes, replies {disp}; '
              f'schema 0x025d, pools {total}B/{biggest}B')


def historical():
    for ext in (253, 269, 274, 276, 277, 278, 279, 280, 281):
        bb, _ = firmware87.build(extended=ext)
        path = LAB.parent / f'W{ext}-LAB' / f'W{ext}.hex'
        tmp = LAB / f'.rebuild{ext}.hex'
        bb.write(tmp)
        got = hashlib.sha256(tmp.read_bytes()).hexdigest()
        want = hashlib.sha256(path.read_bytes()).hexdigest()
        tmp.unlink()
        assert got == want, (ext, got, want)
        print(f'PASS historical W{ext} rebuild byte-identical '
              f'{got[:12]}')


if __name__ == '__main__':
    model()
    firmware()
    historical()
