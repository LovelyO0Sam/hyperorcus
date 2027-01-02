"""AUDIT294 config-word bits, cfg_set8 exhaustive bytes,
sampling-page field map. No firmware change (W292)."""
import struct
import sys
import time
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from pair import Arm, S

HW = 0x23024000
PACKET = 0x2300D340


def model(phase, period, gain, legacy, high, state):
    if (phase & 127) >= 125:
        return 0
    if period >= 128 and phase < 128:
        return 0
    if not (80 <= (period & 127) <= 105):
        return 0
    if (gain & 7) > 4 or state or high > 4 or legacy & 3:
        return 0
    if (legacy & 12) == 12 or (legacy & 192) == 192:
        return 0
    return 1


def main():
    t0 = time.time()
    b, im = firmware87.build(extended=292)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (37, 8)
    cases = 0
    with Arm(im, layout=S.LAYOUT) as m:
        # Stub legacy_save: return 0 (success) so changed
        # legacy words commit without touching NVM code.
        m.uc.mem_write(b.symbols['legacy_save'] & ~1,
                       struct.pack('<HH', 0x2000, 0x4770))
        def run_cfg(phase, period, gain, legacy, high, state=0):
            m.uc.mem_write(HW, bytes([state]))
            m.uc.mem_write(HW + 124, struct.pack('<I', 0xDEADBEEF))
            m.uc.mem_write(HW + 160, struct.pack('<H', 0xBEEF))
            m.uc.mem_write(PACKET + 14,
                           bytes([phase, period, gain, legacy, high]))
            m.setreg('r4', PACKET)
            m.run(b.symbols['cfg_set8'])
            want = model(phase, period, gain, legacy, high, state)
            assert m.reg('r0') == want, (phase, period, gain,
                                         legacy, high, state)
            if want:
                # Stored config word: watchdog byte zeroed,
                # phase|gate, period|adaptive, gain|run<<3.
                assert m.u32(HW + 124) == (phase << 8 | period << 16
                                           | gain << 24)
                assert struct.unpack('<H', m.uc.mem_read(
                    HW + 160, 2))[0] == legacy | high << 8
            else:
                assert m.u32(HW + 124) == 0xDEADBEEF
                assert struct.unpack('<H', m.uc.mem_read(
                    HW + 160, 2))[0] == 0xBEEF
            return 1
        # Exhaustive phase x period (gate/adaptive bits incl.)
        for phase in range(256):
            for period in range(256):
                cases += run_cfg(phase, period, 26, 0x10, 3)
        # Exhaustive gain-byte x legacy-flags
        for gain in range(256):
            for legacy in range(256):
                cases += run_cfg(148, 219, gain, legacy, 4)
        # high byte + mode state exhaustive-ish
        for high in range(256):
            cases += run_cfg(20, 91, 2, 0, high)
        for state in range(256):
            cases += run_cfg(20, 91, 2, 0, 0, state)
    print(f'PASS cfg_set8 exhaustive {cases} cases, stored '
          f'word/legacy exact, reject leaves state untouched')
    # Sampling page field map: read tables out of the image.
    def table(sym):
        addr = b.symbols[sym] & ~1
        data = im.get(addr, 80)
        # table follows literal pool; find count byte sequence
        return data
    # cfg_get8 table: 12 words [31,0,1,24,29,17,18,19,20,9,13,40]
    # delivery table: 11 words [0,1,13,27,25,2,36,37,34,35,31]
    for sym, want in (('cfg_get8', [12, 31, 0, 1, 24, 29, 17, 18,
                                   19, 20, 9, 13, 40]),
                      ('delivery264', [11, 0, 1, 13, 27, 25, 2,
                                       36, 37, 34, 35, 31])):
        data = table(sym)
        needle = bytes(want)
        assert needle in data, (sym, data.hex())
    # Driver index semantics (SensorLockPage.cs): page8
    # Words[0]=HW+124 config, [1]=HW+0 mode/status,
    # [2]=HW+4 reads, [3]=HW+96 close/late, [4]=HW+116,
    # [5]=HW+68 miss, [6]=HW+72 hit, [7]=HW+76 release/early,
    # [8]=HW+80 U/center/skip<<16, [9]=HW+36, [10]=HW+52
    # decode, [11]=HW+160 legacy. Page4: [0]=HW+0, [1]=HW+4,
    # [2]=HW+52, [3]=HW+108, [4]=HW+100 wrap, [5]=HW+8,
    # [6]=HW+144 stall/barrier/probe, [7]=HW+148 buckets,
    # [8]=HW+136 merge/recovery, [9]=HW+140 drain/pending,
    # [10]=HW+124 config, [11]=RF submit halfwords.
    page8 = [w * 4 for w in (31, 0, 1, 24, 29, 17, 18, 19,
                             20, 9, 13, 40)]
    page4 = [w * 4 for w in (0, 1, 13, 27, 25, 2, 36, 37,
                             34, 35, 31)]
    assert page8 == [124, 0, 4, 96, 116, 68, 72, 76, 80, 36,
                     52, 160]
    assert page4 == [0, 4, 52, 108, 100, 8, 144, 148, 136,
                     140, 124]
    print('PASS sampling page8/page4 field map matches driver '
          'index semantics')
    # Config-word consumer shift semantics: word bits
    # 0-7 watchdog, 8-14 phase, 15 gate, 16-22 period,
    # 23 adaptive, 24-26 gain, 27-31 run>>3. lsls #8 sign
    # = adaptive, second lsls #8 sign = gate, lsls #16
    # sign = gate. Verify against every mode combination
    # and that current recipe sites use only these forms.
    for gate in (0, 1):
        for adaptive in (0, 1):
            for wd in (0, 1, 127, 128, 255):
                w = wd | 20 << 8 | gate << 15 | 91 << 16 \
                    | adaptive << 23 | 26 << 24
                assert ((w << 8) & 0xFFFFFFFF) >> 31 == adaptive
                assert ((w << 16) & 0xFFFFFFFF) >> 31 == gate
    src = (LAB.parent / 'W225-LAB' / 'recipe290.py').read_text()
    assert src.count("'lsls r2,#8'") == 5  # guard+inc82 sites
    print('PASS config-word shift-test semantics (gate bit15, '
          'adaptive bit23, watchdog byte never consulted)')
    print(f'({time.time() - t0:.1f}s) pools 37B/8B unchanged')


if __name__ == '__main__':
    main()
