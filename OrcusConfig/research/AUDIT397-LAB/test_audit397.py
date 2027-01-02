"""AUDIT397 hw_arm_b final-state exact differential.

Random garbage HW, transport byte, SPI END IPR:
compare full HW 256B, TX buffer, SPIM/TIMER/GPIO/
DPPIC windows and rc=1 vs model. Key semantics:
HW+0x69 = IPR | (transport&7), IPR := 0x20; diag
56..84 + epoch counters zeroed; watchdog byte 124
zeroed, config bytes 125..127 preserved; TX marker
words gate-only (0x41C0/0x40C0) vs marker (7/0);
CC table 32/416/1997/1120/768/1616; publishers from
HW+16; mode=3; TIMER started last.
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
SPIM = 0x5F9A5000
TIMER = 0x5F9A3000
GPIO = 0x5F938000
DPPIC = SPIM - 0x4000
TXBUF = 0x2FC0E800
IPR = 0xE000E5A5
TRANSPORT = 0x2300E707


def put(buf, off, val):
    struct.pack_into('<I', buf, off, val & 0xFFFFFFFF)


def model(hw, transport, ipr):
    hw = bytearray(hw)
    hw[0x69] = ipr | (transport & 7)
    for off in range(0x38, 0x58, 4):
        put(hw, off, 0)
    hw[0x68] = 0
    struct.pack_into('<H', hw, 0x6A, 0)
    put(hw, 0x6C, 0)
    hw[33] = 0
    for off in (20, 24, 36, 40, 44, 100, 120, 116):
        put(hw, off, 0)
    struct.pack_into('<H', hw, 82, 0)
    put(hw, 136, 0)
    struct.pack_into('<H', hw, 142, 0)
    struct.pack_into('<Q', hw, 144, 0)
    hw[124] = 0
    put(hw, 0x34, 0)
    put(hw, 0x58, 0)
    put(hw, 0x5C, 0)
    hw[1] = 0
    for off in (4, 8, 0xC, 0x1C, 0x60):
        put(hw, off, 0)
    hw[0] = 3
    return hw


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(397)
    with Arm(im, layout=S.LAYOUT) as m:
        for base in (SPIM, TIMER, GPIO, DPPIC, TXBUF,
                     0xE000E000):
            try:
                m.uc.mem_map(base, 0x1000)
            except Exception:
                pass
        for trial in range(3000):
            hw = rng.randbytes(256)
            transport = rng.randrange(256)
            ipr = rng.choice([0, 0x20, 0x60, 0xE0])
            m.uc.mem_write(HW, hw)
            m.uc.mem_write(TRANSPORT, bytes([transport]))
            m.uc.mem_write(IPR, bytes([ipr]))
            for base, n in ((SPIM, 0x800), (TIMER, 0x600),
                            (GPIO, 0x100), (DPPIC, 0x600),
                            (TXBUF, 0x40)):
                m.uc.mem_write(base, b'\xA5' * n)
            rc = m.run(b.symbols['hw_arm_b'])
            assert rc == 1, trial
            want_hw = model(hw, transport, ipr)
            assert bytes(m.uc.mem_read(HW, 256)) == \
                bytes(want_hw), trial
            assert m.byte(IPR) == 0x20
            # TX buffer
            gate_only = (hw[125] & 0x80) and not (hw[126] & 0x80)
            tx = struct.unpack('<8I', m.uc.mem_read(TXBUF, 32))
            want_tx = [22, 0, 194,
                       0x41C0 if gate_only else 7,
                       0x40C0 if gate_only else 0,
                       0xA5A5A5A5, 0xA5A5A5A5, 0x7FF]
            assert list(tx) == want_tx, (trial, tx)
            # SPIM/TIMER/GPIO/DPPIC spot exactness
            pub = struct.unpack('<I', hw[16:20])[0]
            checks = {
                SPIM + 0x73C: TXBUF, SPIM + 0x740: 7,
                SPIM + 0x708: 7, SPIM + 0x704: TXBUF + 20,
                SPIM + 0x100: 0, SPIM + 0x104: 0,
                SPIM + 0x108: 0, SPIM + 0x304: 4,
                SPIM + 0x188: 0x80000001, SPIM + 0x80: pub,
                SPIM + 0x8C: 0, SPIM + 0x90: 0,
                TIMER + 4: 1, TIMER + 0xC: 1,
                TIMER + 0x200: 4, TIMER + 0x308: 0xFFFFFFFF,
                TIMER + 0x508: 3, TIMER + 0x510: 0,
                TIMER + 0xD4: 0x80000001,
                TIMER + 0x1C0: pub, TIMER + 0x1C8: 0,
                TIMER: 1, GPIO + 8: 0x80,
                DPPIC + 0x508: hw[2], DPPIC + 0x504: hw[2],
            }
            for addr, val in checks.items():
                assert m.u32(addr) == val, (trial, hex(addr))
            cc = struct.unpack('<6I', m.uc.mem_read(
                TIMER + 0x540, 24))
            assert cc == (32, 416, 1997, 1120, 768, 1616)
            zero_cc = struct.unpack('<6I', m.uc.mem_read(
                TIMER + 0x140, 24))
            assert zero_cc == (0,) * 6
    print('PASS 3000 hw_arm_b final states exact vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
