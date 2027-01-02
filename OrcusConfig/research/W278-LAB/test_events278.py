"""W278 PureSync shutter-gate mode: model + Unicorn checks.

Gate-only mode (gate bit set, adaptive clear) closes the shutter
07:40=0x41 at CC4=288 and releases 07:40=0x40 at CC3=400, 1629
ticks (101.8 us) before the next CC0 motion read, matching the
W234-measured restart latency. Adaptive mode must stay W277.
This test executes the built image: gate schedule wrapper, guard
late-skip (gate) vs release-ASAP (continuous), TX descriptor
selection, schema, pools, and a timing model of the beat chain.
"""
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
import recipe278
from pair import Arm, S, assemble

HW = 0x23024000
TIMER = 0x5F9A3000
CC3, CC4, CAPTURE = TIMER + 0x54C, TIMER + 0x550, TIMER + 0x554


def model():
    # Beat chain timing: read END modeled at tick 169 (W243), guard
    # publish lead +48, write span 57 ticks (2B), period 1997.
    close, release = recipe278.CLOSE, recipe278.RELEASE
    assert close >= 169 + 48, close
    assert release >= close + 57 + 48, release
    lead = 1997 + 32 - release
    assert lead == 1629 and abs(lead / 16 - 101.8) < 0.1
    # Frame restart latency L=100..105 us lands the fresh frame at
    # or just before the next read launch; PureSync's 57 us lead
    # would land it ~45 us early (stale by half a frame age), and
    # the old W243 release (U=91 -> tick 688) lands it after the
    # next read END, which was the 4 kHz mechanism.
    for lat_us in (100, 102.5, 105):
        done = release + lat_us * 16
        assert 1997 - 80 <= done <= 1997 + 32 + 137, (lat_us, done)
    assert 688 + 102.5 * 16 > 1997 + 169  # W243 release too late
    # Skip accounting identity over a synthetic beat stream with
    # occasional late ENDs: every scheduled close either releases
    # or is counted as a skip (close-late or release-late).
    close_c = release_c = skip_c = 0
    for beat in range(8000):
        now = 169 + (140 if beat % 997 == 0 else 0)
        if now + 48 > close:
            skip_c += 1
            continue
        close_c += 1
        rel_now = close + 57 + (120 if beat % 613 == 0 else 0)
        if rel_now + 48 > release:
            skip_c += 1
            continue
        release_c += 1
    assert close_c - release_c <= skip_c
    assert release_c > 7900, (close_c, release_c, skip_c)
    print(f'model: close {close} release {release} lead {lead} ticks; '
          f'synthetic 8000 beats close {close_c} release {release_c} '
          f'skip {skip_c}')


def firmware():
    b, im = firmware87.build(extended=278)
    free = [(a, z - a) for a, z in b.pools if z > a]
    total = sum(n for _, n in free)
    print(f'pools total {total} max contiguous '
          f'{max(n for _, n in free)} {[(hex(a), n) for a, n in free]}')
    assert total == 32, free

    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(TIMER, 0x1000)
        # Gate schedule wrapper: gate-only (HW+126=91) sets compares
        # and returns phase2 without touching vote state.
        m.uc.mem_write(HW + 40, bytes(range(16)))
        m.put32(HW + 116, 41)
        m.setreg('r0', 1)
        m.setreg('r2', 91)
        m.setreg('r4', HW)
        m.run(b.symbols['edge278'])
        assert m.u32(CC3) == recipe278.RELEASE, m.u32(CC3)
        assert m.u32(CC4) == recipe278.CLOSE, m.u32(CC4)
        assert m.reg('r3') == 2
        assert m.u32(HW + 116) == 42  # close-schedule counter
        assert bytes(m.uc.mem_read(HW + 40, 16)) == bytes(range(16))

        # Guard: gate segment in time passes through untouched.
        def guard(phase, capture, gate=True):
            word = (91 << 16) | ((20 | (128 if gate else 0)) << 8)
            m.put32(HW + 124, word)
            m.uc.mem_write(HW + 82, struct.pack('<H', 7))
            m.put32(CAPTURE, capture)
            m.put32(CC3, recipe278.RELEASE)
            m.put32(CC4, recipe278.CLOSE)
            m.setreg('r1', 0x5F9A5000)
            m.setreg('r3', phase)
            m.setreg('r4', HW)
            m.setreg('r6', 0)
            m.run(b.symbols['deadline278'])
            skip = struct.unpack('<H', m.uc.mem_read(HW + 82, 2))[0]
            return m.reg('r3'), skip, m.u32(CC3)

        assert guard(2, 200) == (2, 7, recipe278.RELEASE)
        assert guard(3, 300) == (3, 7, recipe278.RELEASE)
        # Late close in gate mode: skip both writes, count it.
        assert guard(2, 260) == (0, 8, recipe278.RELEASE)
        # Late release in gate mode: skip, count, never hard-send
        # (CC3 must not be rewritten to now+48).
        assert guard(3, 380) == (0, 8, recipe278.RELEASE)
        # Continuous mode keeps the old release-ASAP behavior.
        r3, skip, cc3 = guard(3, 380, gate=False)
        assert (r3, skip, cc3) == (3, 7, 428), (r3, skip, cc3)

        # TX descriptor selection, executed from assembled ops:
        # gate-only loads close/release, adaptive/continuous marker.
        scratch = 0x2300F000
        code = assemble(recipe278.TX + ['bx lr'], scratch)
        m.uc.mem_write(scratch, code)
        tx = 0x2300F100
        for word, want in (
                ((91 << 16) | (148 << 8), (0x41C0, 0x40C0)),   # gate
                (((91 | 128) << 16) | (148 << 8), (7, 0)),     # adaptive
                ((91 << 16) | (20 << 8), (7, 0))):             # continuous
            m.put32(HW + 124, word)
            m.uc.mem_write(tx, bytes(32))
            m.setreg('r1', tx)
            m.setreg('r4', HW)
            m.run(scratch)
            got = struct.unpack('<II', m.uc.mem_read(tx + 12, 8))
            assert got == want, (hex(word), got, want)
            assert struct.unpack('<III', m.uc.mem_read(tx, 12)) == \
                (22, 0, 194)

        # Delivery counters page 4 unchanged from W276/W277.
        packet = 0x2300D340
        m.uc.mem_write(HW + 136, struct.pack('<HH', 111, 222))
        m.uc.mem_write(HW + 140, struct.pack('<H', 333))
        m.setreg('r4', packet)
        m.run(b.symbols['delivery264'])
        assert m.u32(packet + 16 + 32) == 111 | (222 << 16)
        assert m.u32(packet + 16 + 36) & 0xFFFF == 333

    # Schema word and NEXT counter increments are in the image.
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    addr = b.symbols['hw167_okcommon']
    ins = list(md.disasm(im.get(addr, 12), addr))
    assert ins[0].mnemonic == 'movw' and ins[0].op_str == 'r2, #0x259'
    isr = b.symbols['hw_isr']
    size = [a['bytes'] for a in b.allocations
            if a['name'] == 'hw_isr'][0]
    text = ' '.join(f'{i.mnemonic} {i.op_str}'
                    for i in md.disasm(im.get(isr, size), isr))
    assert '[r4, #0x4c]' in text  # HW+76 release counter in NEXT
    print('PASS firmware278: gate schedule, guard late-skip vs '
          'continuous ASAP, TX descriptors, delivery, schema 0x0259')
    return b, im


if __name__ == '__main__':
    model()
    firmware()
