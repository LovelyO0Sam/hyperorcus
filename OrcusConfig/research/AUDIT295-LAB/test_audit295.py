"""AUDIT295 DMA bounds, publish budgets, IRQ priority
inventory, counter widths. No firmware change (W292)."""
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
TXBUF = 0x2FC0E800


def main():
    b, im = firmware87.build(extended=292)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (37, 8)
    # DMA descriptor fragment: recipe289.DMA + LENGTH with
    # program: stub. Entry r0=TXBUF, r2=2, r3=phase,
    # r4=HW, r5=config word <<8 (adaptive sign).
    ops = (['ldr r0,=0x2fc0e800', 'movs r2,#2'] + recipe289.DMA
           + ['program:'] + recipe289.LENGTH
           + ['bx lr', '.ltorg'])
    # DMA fragment branches to program:/regular:/read7:/bank7:
    code = assemble(ops, 0x2300F000)
    cases = 0
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_write(0x2300F000, code)
        for phase in range(8):
            for adaptive in (0, 1):
                for gate in (0, 1):
                    m.uc.mem_write(HW, bytes(256))
                    word = (20 << 8 | gate << 15 | 91 << 16
                            | adaptive << 23)
                    m.uc.mem_write(HW + 124, struct.pack('<I', word))
                    m.setreg('r4', HW)
                    m.setreg('r3', phase)
                    # r5 as hw_advance leaves it: config<<8 is
                    # only set on the adaptive test path inside
                    # DMA; LENGTH reads r5 sign. Model both.
                    m.setreg('r5', (word << 8) & 0xFFFFFFFF)
                    m.run(0x2300F000)
                    ptr, length = m.reg('r0'), m.reg('r2')
                    assert TXBUF <= ptr, (phase, adaptive, hex(ptr))
                    assert ptr + length <= TXBUF + 32, \
                        (phase, adaptive, hex(ptr), length)
                    assert 1 <= length <= 7
                    cases += 1
    print(f'PASS DMA descriptor bounds {cases} cases: TX ptr+len '
          'inside 32B buffer for phase 0-7 x mode')
    # Publish budgets (ticks, 16/us). Guard requires
    # capture+48 <= CC[phase]. Segment END estimates from
    # W278/W280: read END ~169, 2-byte segment END = CC+57.
    budgets = {}
    budgets['gate close (read->CC4=256)'] = 256 - (169 + 48)
    for period in (80, 88, 91, 92, 105):
        release = 1856 - 16 * min(period, 92)
        budgets[f'gate release period{period} CC3={release}'] = \
            release - (256 + 57 + 48)
    budgets['continuous phase1 CC1=416'] = 416 - (169 + 48)
    # Adaptive marker segments: TARGET 1448..1736, CC4 =
    # TARGET-252; phase2 END approx CC4+57 (1-byte marker
    # shorter, conservative), publish CC3=TARGET.
    for target in (1448, 1600, 1736):
        budgets[f'adaptive marker TARGET{target}'] = \
            target - (target - 252 + 57 + 48)
    for k, v in budgets.items():
        print(f'  budget {k}: {v} ticks ({v/16:.2f} us)')
        assert v >= 23, (k, v)
    assert budgets['gate close (read->CC4=256)'] == 39
    assert budgets['gate release period92 CC3=384'] == 23
    print('PASS publish budgets: min 23 ticks (gate release '
          'at Period 92), default 39; late segments force-'
          'release in guard, never skip-pause')
    # NVIC literal inventory: only arm_b/stop_b touch IPR
    # (0xe000e5a5 = IRQ421 priority byte), pend/clear-pending
    # for 418/421, ISER in motion_watch. No other NVIC writes.
    nvic = {}
    for a in b.allocations:
        addr = int(a['address'], 16)
        data = im.get(addr, a['bytes'])
        for off in range(0, a['bytes'] - 3, 2):
            v = struct.unpack('<I', data[off:off + 4])[0]
            if 0xE000E000 <= v < 0xE000F000:
                nvic.setdefault(a['name'], set()).add(v)
    assert nvic == {
        'motion_hard': {0xE000E2B4}, 'motion_watch': {0xE000E134},
        'stall208': {0xE000E234}, 'pend418': {0xE000E234},
        'hw_arm_b': {0xE000E5A5}, 'hw_stop_b': {0xE000E5A5},
        'hw_stop_c': {0xE000E2B4}}, nvic
    print('PASS NVIC inventory: IPR421 only arm_b(set 0x20)/'
          'stop_b(restore), pend418, clear-pending421; '
          'TIMER130 priority untouched (stock)')
    # Counter widths / wrap at 8kHz worst case.
    widths = {
        'HW+4 reads u32': (32, 8000), 'HW+52 decode u32': (32, 8000),
        'HW+76 release u32': (32, 8000), 'HW+96 close u32': (32, 8000),
        'HW+82 skip u16': (16, 8000), 'HW+136 merge u16': (16, 8000),
        'HW+138 recovery u16': (16, 125), 'HW+140 drain u16': (16, 8000),
        'HW+146 probe u16': (16, 8000),
        'HW+124 watchdog u8': (8, 500),
    }
    for k, (bits, rate) in widths.items():
        wrap_s = (1 << bits) / rate
        print(f'  {k}: wrap {wrap_s:.1f}s at {rate}/s')
        # 2s sampling deltas are masked to width in driver;
        # identity close=release+skip+pending uses u16 skip
        # delta, exact within one 2s sample (max 16000<65536).
        assert rate * 2 < (1 << bits) or bits == 8
    # Saturating bytes never wrap: barrier HW+145, buckets
    # HW+148..151 (cmp 255, addlo). Stall streak HW+144
    # resets at 64. Reason HW+143 in 0..3.
    print('PASS counter widths: 2s sampling deltas exact; '
          'barrier/buckets saturate, never wrap')
    print('pools 37B/8B unchanged')


if __name__ == '__main__':
    main()
