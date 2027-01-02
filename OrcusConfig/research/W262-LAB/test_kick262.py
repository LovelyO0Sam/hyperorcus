"""W259: takeover SPI END runs the stock RF pump at the EXIT, stock order.

The W258 field capture (110 stalls, max gap 0.712 ms, wide per-report count
band) showed the residual merged deltas come from pump-at-ENTRY: W258 ran
FUN_0e075880 before the phase machine, so a busy RF callback list delayed
the next DMA publisher, the sensor read slipped past the TIMER130 compare
and that tick's motion merged into the next report. The stock dedicated
handlers run the pump at their EXIT (SPI END 0x0e06d810 bl 0xe075880,
0e06d814 bl 0xe0753c0, then pop; TIMER130 0e06dd74/0e06dd78 identical), so
W259 funnels every takeover ISR exit through one epilogue (bl pump, pop)
and leaves the per-END poke to the stock TIMER130 tail plus shared stubs.
"""
from fixture262 import *

PUMP = 0x0e075880
POKE = 0x0e0753c0
PUMP_LIST = 0x2300d474
PUMP_ARG = 0x2300d470
KERNEL = 0x2300de38
ICSR = 0xe000ed04
PROBE_FN = 0x23021e10
PROBE_CNT = 0x23021e20
PROBE_NODE = 0x23021e00
PROBE_ARG = 0x23021e24


def arm_both(m, rf, phase=20, base=219, gain=2, run=24):
    m.stub(0xe07ef18, value=0)
    m.uc.mem_write(e1.TRANSPORT, bytes([rf]))
    m.uc.mem_write(0x2300e707, bytes([rf]))
    data = bytes([128 | phase, base, gain | (0 if run == 40 else run), 0, 0])
    if rf:
        assert remote(m, 8, True, data, 16)[0] == 160
        assert remote(m, 10, True)[0] == 160
    else:
        cfg = bytearray(setpkt(0x7f58))
        cfg[14:19] = data
        assert call(m, bytes(cfg))[0] == 160 and call(m, setpkt(0x7f5a))[0] == 160


def probe_fn_image():
    # Hand-assembled: ldr r0,[pc,#8]; ldr r1,[r0]; adds r1,#1; str r1,[r0];
    # bx lr; nop; .word PROBE_CNT  (literal included, 16 bytes)
    import struct as _s
    return bytes.fromhex('0248016801310160704700bf') + _s.pack('<I', PROBE_CNT)


def main():
    b, im = B.build()
    cases = 0
    # 0) image shape: IRQ421 -> hw_isr; entry runs NOTHING before the magic
    #    check; every exit lands on the kick epilogue (bl pump, pop).
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    from pair import assemble
    d = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    vec = 0x0e067000 + 4 * (16 + 421)
    assert im.u32(vec) == (b.symbols['hw_isr'] | 1)
    rows = list(d.disasm(im.get(b.symbols['hw_isr'], 8), b.symbols['hw_isr']))
    assert [(r.mnemonic, r.op_str) for r in rows[:2]] == [
        ('push', '{r0, r1, r2, r3, r4, r5, r6, lr}'),
        ('ldr', 'r4, [pc, #0x138]')], rows[:2]
    kick = b.symbols['hw_isr_kick']
    krows = list(d.disasm(im.get(kick, 10), kick))
    assert [(r.mnemonic, r.op_str) for r in krows] == [
        ('bl', f'#{PUMP:#x}'), ('bl', f'#{POKE:#x}'),
        ('pop', '{r0, r1, r2, r3, r4, r5, r6, pc}')], krows
    # every exit inside hw_isr/advance/realign branches to the epilogue
    for name, sym, n in (('hw_isr', b.symbols['hw_isr'], 380),
                         ('hw_advance', b.symbols['hw_advance'], 160),
                         ('hw_realign', b.symbols['hw_realign'], 146)):
        data = im.get(sym, n)
        hits = [off for off in range(0, n - 3, 2)
                if data[off:off + 4] == assemble(f'b.w #{kick:#x}', sym + off)]
        assert hits, name
        if name == 'hw_isr':
            assert len(hits) == 2, (name, hits)  # state2 + hw_isr_ret
        if name == 'hw_advance':
            assert len(hits) == 2, (name, hits)  # phase>=5 pop + done
    cases += 1
    # 1) wiring: the pump is entered on every active END exit, wired+wireless.
    #    The harness stops at the hw_deferred -> stock-TIMER130 boundary, so
    #    the per-tick poke is covered by case 3's byte checks, not emulation.
    for rf in (0, 1):
        with Arm(im, layout=S.LAYOUT) as m:
            init_hw(m)
            arm_both(m, rf)
            hits = []
            m.stub(PUMP, effect=lambda c: hits.append('p'))
            m.stub(POKE, effect=lambda c: hits.append('k'))
            for i in range(3):
                cycle(m, b, 164, markers=(190 + i, 191 + i))
            assert hits.count('p') >= 12, (rf, hits.count('p'))
            assert hits.count('k') >= 12, (rf, hits.count('k'))
            cases += 1
    # 2) real pump behaviour: a pending callback list node is drained and the
    #    flag cleared by the takeover END path, both transports.
    for rf in (0, 1):
        with Arm(im, layout=S.LAYOUT) as m:
            init_hw(m)
            arm_both(m, rf)
            node = PROBE_NODE
            m.uc.mem_write(PUMP_LIST, node.to_bytes(4, 'little'))
            m.uc.mem_write(0x2300d47c, (1).to_bytes(4, 'little'))
            m.uc.mem_write(PUMP_ARG, PROBE_ARG.to_bytes(4, 'little'))
            m.uc.mem_write(node, bytes(4))            # next = NULL
            m.uc.mem_write(node + 8, (PROBE_FN | 1).to_bytes(4, 'little'))
            m.uc.mem_write(PROBE_FN, probe_fn_image())
            m.uc.mem_write(PROBE_CNT, bytes(4))
            m.uc.mem_write(KERNEL + 0x14, (1).to_bytes(4, 'little'))
            cycle(m, b, 164, markers=(190, 191))
            assert m.u32(KERNEL + 0x14) == 0          # pump ran and cleared
            assert m.u32(PROBE_CNT) >= 1              # list callback executed
            cases += 1
    # 3) poke wiring: W259's per-END poke lives in the UNCHANGED stock
    #    TIMER130 tail (bl pump; bl poke at 0x0e06dd74/78) reached by every
    #    hw_deferred exit; verify the tail bytes and the tail jump.
    from pair import assemble
    assert im.get(0x0e06dd74, 4) == assemble(f'bl #{PUMP:#x}', 0x0e06dd74)
    assert im.get(0x0e06dd78, 4) == assemble(f'bl #{POKE:#x}', 0x0e06dd78)
    sym = b.symbols['hw_deferred']
    data = im.get(sym, 116)
    enc = assemble('b.w #0xe06dd0c', sym)  # re-encode per offset
    assert any(data[off:off + 4] == assemble('b.w #0xe06dd0c', sym + off)
               for off in range(0, 112, 2)), 'hw_deferred stock tail jump'
    cases += 1
    # 4) hw_deferred decode tick pumps too (stock TIMER130 tail fall-through).
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m)
        arm_both(m, 1)
        install_worker(m, 1)
        m.uc.mem_write(KERNEL + 0x14, (1).to_bytes(4, 'little'))
        cycle(m, b, 164, markers=(190, 191), worker=True)
        drain(m, b)
        assert m.u32(KERNEL + 0x14) == 0
        cases += 1
    # 5) SPI END IPR: 0x20 on BOTH transports while armed; saved value
    #    restored on stop.
    for old in (0x80, 0x60, 0xE0):
        for rf in (0, 1):
            with Arm(im, layout=S.LAYOUT) as m:
                init_hw(m)
                m.uc.mem_write(0xe000e5a5, bytes([old]))
                arm_both(m, rf)
                assert m.byte(0xe000e5a5) == 0x20, (old, rf, m.byte(0xe000e5a5))
                assert (m.byte(HW + 0x69) & 0xe0) == (old & 0xe0)
                assert (m.byte(HW + 0x69) & 7) == rf
                assert m.byte(HW) == 3
                assert cycle(m, b, 164)[0] in range(80, 106)
                if rf:
                    assert remote(m, 9, True)[0] == 160
                else:
                    assert call(m, setpkt(0x7f59))[0] == 160
                assert m.byte(0xe000e5a5) == old, (old, rf, m.byte(0xe000e5a5))
                cases += 1
    # 6) schema 0x0247 on the page 8 reply (wired and wireless relay).
    for rf in (0, 1):
        with Arm(im, layout=S.LAYOUT) as m:
            init_hw(m)
            arm_both(m, rf)
            reply = remote(m, 8) if rf else call(m, getpkt(8))
            assert reply[14:16] == b'\x4a\x02', reply[14:16].hex()
            cases += 1
    # 7) pump/poke stock bytes untouched by the patcher.
    assert im.get(PUMP, 8).hex() == '10b5eff311846023'
    assert im.get(POKE, 8).hex() == '054b9a699b689a42'
    print('PASS', cases, 'W260 kick/priority/schema cases')


if __name__ == '__main__':
    main()
