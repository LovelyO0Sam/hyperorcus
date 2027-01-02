"""AUDIT293 NEXT phase sequence model sweep."""
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
import recipe289
from pair import Arm, S, assemble

HW = 0x23024000
SAMPLE = 0x2FC0E814
CC = 0x5F9A354C


def main():
    b, im = firmware87.build(extended=292)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (37, 8)
    # Standalone NEXT with stub exits recording route in r0.
    ops = list(recipe289.NEXT)
    # recipe243.NEXT tail is inside ordinary_write; cut it.
    i = ops.index('ordinary_write:')
    ops = ops[:i] + ['ordinary_write:', 'movs r0,#1', 'bx lr', 'inc_phase:', 'movs r0,#1', 'bx lr',
                     'next_done:', 'movs r0,#2', 'bx lr', '.ltorg']
    # next_done label already referenced; ensure single definition.
    assert ops.count('next_done:') == 1, ops
    code = assemble(ops, 0x2300F000)
    cases = 0
    with Arm(im, layout=S.LAYOUT) as m:
        for base in (0x5F9A3000, 0x2FC0E000):
            try:
                m.uc.mem_map(base, 0x1000)
            except Exception:
                pass
        m.uc.mem_write(0x2300F000, code)
        for mode, cfg in (('continuous', (20, 91, 1)),
                          ('gate', (20 | 128, 91, 1)),
                          ('adaptive', (20 | 128, 91 | 128, 1))):
            for phase in range(7):
                for marker in (0, 1, 2, 255):
                    for diff in (0, 1, 255):
                        for poll in (0, 1, 2, 3):
                            for target in (0, 1448, 1736, 0xFFFFFFFF):
                                m.uc.mem_write(HW, bytes(256))
                                m.uc.mem_write(HW + 124, bytes(
                                    [0, cfg[0], cfg[1], cfg[2]]))
                                m.uc.mem_write(HW + 4, struct.pack('<I', poll))
                                m.uc.mem_write(HW + 41, bytes([0xAA, 0, 0xBB]))
                                m.uc.mem_write(HW + 112, struct.pack('<I', target))
                                m.uc.mem_write(HW + 121, bytes([marker, 0, diff]))
                                m.uc.mem_write(SAMPLE, bytes([0x5A]) + bytes(7))
                                m.uc.mem_write(CC, struct.pack('<II', 111, 222))
                                m.setreg('r4', HW)
                                m.setreg('r3', phase)
                                m.run(0x2300F000)
                                route = m.reg('r0')
                                new_phase = m.reg('r3')
                                if mode != 'adaptive' or phase != 3:
                                    assert route == 1, (mode, phase, route)
                                elif marker == 0:
                                    assert route == 2
                                    assert m.byte(HW + 41) == 0x5A
                                    assert m.byte(HW + 121) == 2
                                    assert m.u32(CC) == target
                                    assert m.u32(CC + 4) == (target - 252) & 0xFFFFFFFF
                                    want = 1 if diff and poll % 2 == 0 else 2
                                    assert new_phase == want, (diff, poll, new_phase)
                                else:
                                    assert route == 2
                                    assert m.byte(HW + 43) == 0x5A
                                    assert new_phase == 0
                                cases += 1
    print(f'PASS NEXT sequence model sweep {cases} cases, pools 37B/8B')


if __name__ == '__main__':
    main()
