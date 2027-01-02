"""AUDIT357 cfg_set8 malformed config-word Unicorn scan.

20000 random request bytes 14..18, armed state, stored
legacy halfword and legacy_save result against the real
W293 cfg_set8, checked against an independent model:
accept set, atomic commit of HW+124/HW+160 only on
success, no state change on any rejection.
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
REQ = 0x2300F200


def model(b, armed, legacy_stored, save_rc):
    if (b[0] & 127) >= 125:
        return 0, None
    if b[1] >= 128 and b[0] < 128:
        return 0, None
    if (b[1] & 127) - 80 > 25 or (b[1] & 127) < 80:
        return 0, None
    if (b[2] & 7) > 4:
        return 0, None
    if armed:
        return 0, None
    if b[4] > 4 or b[3] & 3 or (b[3] & (b[3] >> 1)) & 0x44:
        return 0, None
    legacy = b[3] | b[4] << 8
    if legacy != legacy_stored and save_rc:
        return 0, None
    word = ((b[0] | b[1] << 8 | b[2] << 16) << 8) & 0xFFFFFFFF
    return 1, (word, legacy)


def main():
    bld, im = firmware87.build(extended=293)
    rng = random.Random(357)
    accepted = 0
    with Arm(im, layout=S.LAYOUT) as m:
        for it in range(20000):
            # Bias half the cases toward the accept region.
            if rng.randrange(2):
                b = [rng.randrange(125) | rng.choice([0, 128]),
                     rng.randrange(80, 106) | rng.choice([0, 128]),
                     rng.randrange(5) | rng.randrange(32) << 3,
                     rng.choice([0, 0x10, 0x20, 0x30, 0x40,
                                 0x80, 0x90, 0xA0]),
                     rng.randrange(5)]
                if b[1] >= 128:
                    b[0] |= 128
            else:
                b = [rng.randrange(256) for _ in range(5)]
            armed = rng.choice([0, 0, 0, 1, 3])
            legacy_stored = rng.choice(
                [b[3] | b[4] << 8, rng.randrange(0x10000)])
            save_rc = rng.choice([0, 0, 1])
            want_rc, commit = model(b, armed, legacy_stored,
                                    save_rc)
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(HW, bytes([armed]))
            m.uc.mem_write(HW + 124, struct.pack('<I', 0xDEADBEEF))
            m.uc.mem_write(HW + 160,
                           struct.pack('<H', legacy_stored))
            m.uc.mem_write(REQ, bytes(32))
            m.uc.mem_write(REQ + 14, bytes(b))
            # legacy_save stub via hook (rewriting executed
            # code would hit Unicorn's stale JIT cache).
            m.stub(bld.symbols['legacy_save'], save_rc)
            m.setreg('r4', REQ)
            rc = m.run(bld.symbols['cfg_set8'])
            assert rc == want_rc, (it, b, armed, legacy_stored,
                                   save_rc, rc, want_rc)
            if commit:
                accepted += 1
                assert m.u32(HW + 124) == commit[0]
                assert struct.unpack(
                    '<H', m.uc.mem_read(HW + 160, 2))[0] == commit[1]
            else:
                assert m.u32(HW + 124) == 0xDEADBEEF, b
                assert struct.unpack(
                    '<H', m.uc.mem_read(HW + 160, 2))[0] == \
                    legacy_stored, b
    print(f'PASS 20000 cfg_set8 cases vs model '
          f'({accepted} accepted, atomic commit/reject)')


if __name__ == '__main__':
    main()
