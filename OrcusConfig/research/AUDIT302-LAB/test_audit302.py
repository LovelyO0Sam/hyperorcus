"""AUDIT302 hw_deferred decode gating model.

TIMER130 deferred entry: magic/mode/depth gates route
to stock tick; depth0 in takeover runs stall208 then
stock tick; depth>0 pops one sample via dequeue276,
bumps decode counter HW+52, sets 0x2300f37d, calls
stock decode (sp+1, len6), then stock tick.
No firmware change.
"""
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
BXLR = struct.pack('<H', 0x4770)


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    hits = []
    with Arm(im, layout=S.LAYOUT) as m:
        # Stub stock decode / stock tick / stall208.
        m.uc.mem_map(0xE000E000, 0x1000)  # NVIC pend418
        names = {0xE07EF18: 'decode', 0xE06DD0C: 'tick',
                 b.symbols['stall208'] & ~1: 'stall'}
        for addr in names:
            m.uc.mem_write(addr, BXLR)
        m.uc.hook_add(UC_HOOK_CODE,
                      lambda uc, a, sz, d: hits.append(names[a])
                      if a in names else None)

        def run(magic=0x57313637, mode=3, depth=0):
            hits.clear()
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(HW + 48, struct.pack('<I', magic))
            m.uc.mem_write(HW, bytes([mode]))
            m.uc.mem_write(HW + 104, bytes([depth]))
            # first sample: motion XY 100,-50
            m.uc.mem_write(HW + 88, bytes(
                [0, 0x80, 0xB7]) + struct.pack('<hh', 100, -50)
                + bytes([0]))
            m.uc.mem_write(0x2300F37D, bytes([0]))
            m.run(b.symbols['hw_deferred'])
            return list(hits)

        assert run(magic=0) == ['tick']
        assert run(mode=0) == ['tick']
        assert run(mode=2) == ['tick']
        print('PASS magic/mode gates route to stock tick only')
        assert run(depth=0) == ['stall', 'tick']
        print('PASS depth0 takeover runs stall208 then tick')
        got = run(depth=1)
        assert got == ['decode', 'tick'], got
        assert m.u32(HW + 52) == 1
        assert m.uc.mem_read(0x2300F37D, 1) == b'\x01'
        assert m.uc.mem_read(HW + 104, 1) == b'\x00'
        print('PASS depth1 pop+decode counter+flag+stock decode')
        got = run(depth=2)
        assert got == ['decode', 'tick'], got
        assert m.uc.mem_read(HW + 104, 1) == b'\x01'
        print('PASS depth2 pops exactly one per deferred tick')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
