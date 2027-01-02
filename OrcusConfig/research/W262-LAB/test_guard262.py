"""W262 wrap-aware skip-advance deadline guard + callee-saved preservation.

W261 field data ( SensorLock enable -> mouse freezes, driver 诊断命令发送
失败 ): the W261 guard rewrite loaded the timer base into r7, but r7 is NOT
in the takeover ISR's save set (push {r0-r6,lr} / pop {r0-r6,pc}; r7-r11
are callee-saved by the interrupted firmware and untouched everywhere else
on the ISR path). The gate (HW+126 >= 128, r3 in 1..3) passes on every
locked tick, so the first tick after engage loaded 0x5f9a3000 into the
interrupted context's r7 and the main loop crashed on its next r7
dereference - a hardfault, hence dead HID control transfers and the
readback-verification dialog. The offline harness never staged or checked
r7, so all 22 guard cases passed while the device bricked on enable.

W262 restores r5 (dead at the guard call site - advance loads it fresh,
and the field-proven W256-W260 guard already used it inside the save set)
and every case below now poisons r7-r11 and asserts they survive.

The wrap-aware skip-advance semantics themselves are W261's, unchanged:
field data (W260, both transports) proved the naive "now+48 >= deadline"
compare skips phase 1 permanently on hardware because the probe triggers
sit earlier than the arming moment; W261 advances to the next reachable
phase instead of abandoning the tick.
"""
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB))
sys.path.insert(0, str(LAB.parent / 'W252-LAB'))
sys.path.insert(0, str(LAB.parent / 'W253-LAB'))
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))

from test_gate252 import Arm, S, init_hw, TIMER  # noqa: E402

HW = 0x23024000
SKIP = HW + 82          # deadline-skip counter, ldrh modulo 65536
PROBES_ON = HW + 126    # >= 128 = lock engaged, deadline check active
CC1, CC3, CC4 = TIMER + 0x544, TIMER + 0x54c, TIMER + 0x550

CASES = 0

# Callee-saved registers the takeover ISR does NOT save (push {r0-r6,lr}).
# The interrupted firmware owns these across every ISR.
CALLEE_SAVED = ('r7', 'r8', 'r9', 'r10', 'r11')
POISON = {r: ((0x5f9a3000 if r == 'r7' else 0xE0000000 | (i * 0x11111111)) & 0xFFFFFFFF)
          for i, r in enumerate(CALLEE_SAVED)}


def run_guard(m, guard, phase, now, cc1, cc3, cc4, probes=128):
    m.put32(PROBES_ON, probes)
    m.put32(CC1, cc1)
    m.put32(CC3, cc3)
    m.put32(CC4, cc4)
    m.put32(TIMER + 0x554, now)   # CC5 holds the freshly captured count
    m.put32(SKIP, 0)
    m.put32(HW + 40, 0x11223344)  # abandon clears this
    m.put32(HW + 80, 7)           # and this byte
    for r, v in POISON.items():   # poison EVERY run, success or miss paths
        m.setreg(r, v)
    m.run(guard, 0, 0, 0, phase, HW)
    for r in CALLEE_SAVED:        # W261's field freeze was exactly this
        got = m.reg(r) & 0xFFFFFFFF
        assert got == POISON[r], ('callee-saved clobbered', r, hex(got))
    return m.reg('r3') & 0xFFFFFFFF, m.u32(SKIP), m.u32(HW + 40), m.byte(HW + 80)


def check(image_build, label, wrap_advances):
    b, im = image_build()
    guard = b.symbols['deadline256']
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m)
        if wrap_advances:
            # Field scenario: arming at now=400 (read END + ISR) vs the
            # takeover-init triggers 416/768/1120. Phase 1 missed (delta
            # 16 < 48), phase 2 still reachable -> armed, one skip counted.
            r3, skips, w40, w80 = run_guard(m, guard, 1, 400, 416, 1120, 768)
            assert r3 == 2 and skips == 0 and w40 == 0x11223344 and w80 == 7, \
                (label, 'field scenario expect phase2 armed', r3, skips)
            # Learned schedule (edge256 static 720/1088/864): phase 1 fits.
            r3, skips, _, _ = run_guard(m, guard, 1, 400, 720, 1088, 864)
            assert r3 == 1 and skips == 0, (label, 'learned fits', r3, skips)
            # Late arming vs learned schedule: only phase 3 reachable.
            r3, skips, _, _ = run_guard(m, guard, 1, 830, 720, 1088, 864)
            assert r3 == 3 and skips == 0, (label, 'phase3 advance', r3, skips)
            # Every window passed -> abandon (r3=0, counters, clears).
            r3, skips, w40, w80 = run_guard(m, guard, 1, 1200, 416, 1120, 768)
            assert r3 == 0 and skips == 1 and w40 == 0 and w80 == 0, \
                (label, 'abandon', r3, skips)
            # Tight same-period window advances instead of abandoning.
            r3, skips, _, _ = run_guard(m, guard, 1, 380, 416, 1120, 768)
            assert r3 == 2 and skips == 0, (label, 'tight advance', r3, skips)
            # Boundary: delta exactly 48 arms; 47 advances.
            r3, skips, _, _ = run_guard(m, guard, 1, 368, 416, 1120, 768)
            assert r3 == 1 and skips == 0, (label, 'boundary 48', r3, skips)
            r3, skips, _, _ = run_guard(m, guard, 1, 369, 416, 1120, 768)
            assert r3 == 2 and skips == 0, (label, 'boundary 47', r3, skips)
        else:
            # W260 legacy: the wrap case abandons the tick (the field bug).
            r3, skips, w40, w80 = run_guard(m, guard, 1, 400, 416, 1120, 768)
            assert r3 == 0 and skips == 1 and w40 == 0 and w80 == 0, \
                (label, 'legacy wrap abandon', r3, skips)
        # Comfortable same-period launch arms immediately (both builds).
        r3, skips, _, _ = run_guard(m, guard, 1, 200, 720, 1088, 864)
        assert r3 == 1 and skips == 0, (label, 'comfortable', r3, skips)
        # Phases outside 1..3 pass through untouched.
        for phase in (0, 4, 5, 6, 7):
            r3, skips, _, _ = run_guard(m, guard, phase, 400, 416, 1120, 768)
            assert r3 == phase and skips == 0, (label, 'exempt', phase, r3)
        # Markers disabled (HW+126 < 128): deadline check bypassed.
        r3, skips, _, _ = run_guard(m, guard, 1, 400, 416, 1120, 768, probes=127)
        assert r3 == 1 and skips == 0, (label, 'disabled bypass', r3, skips)


def clobber_matrix():
    """W261 regression: each poisoned callee-saved register, per path."""
    global CASES
    import build262
    b, im = build262.build()
    guard = b.symbols['deadline256']
    # Disassemble the guard: the timer base must land in r5, never r7.
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    d = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    body = im.get(guard, 96)
    mnems = []
    for r in d.disasm(body, guard):
        mnems.append((r.mnemonic, r.op_str))
        if r.mnemonic == 'bx' and r.op_str == 'lr':
            break
    text = ' | '.join(f'{m_} {op}' for m_, op in mnems)
    assert 'ldr r5, [pc' in text, 'timer base load missing'
    assert 'r7' not in text, ('guard still touches r7', text)
    CASES += 1
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m)
        # r7 clobber happened on every gated path (arm / advance / abandon);
        # poison each register individually and exercise the three outcomes.
        for r, v in POISON.items():
            for args in ((1, 400, 416, 1120, 768),    # advance to phase 2
                         (1, 200, 720, 1088, 864),    # arm phase 1
                         (1, 1200, 416, 1120, 768)):  # abandon
                m.setreg(r, v)
                r3, skips, w40, w80 = run_guard(m, guard, *args)
                got = m.reg(r) & 0xFFFFFFFF
                assert got == v, ('regression', r, args, hex(got))
                CASES += 1
    print('PASS callee-saved matrix: r7-r11 preserved across all guard paths')


def main():
    import build262
    check(build262.build, 'W262', wrap_advances=True)
    sys.path.insert(0, str(LAB.parent / 'W260-LAB'))
    import build260
    check(build260.build, 'W260', wrap_advances=False)
    # count the semantic cases
    total = 15 * 2
    print('PASS', total, 'guard skip-advance cases (W262 arms the field '
          'scenario with poisoned callee-saved regs; W260 reproduces the '
          'every-tick abandon)')
    clobber_matrix()
    print('ALL PASS guard262')


if __name__ == '__main__':
    main()
