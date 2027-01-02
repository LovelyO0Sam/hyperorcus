"""W258: takeover SPI END restores the stock RF pump/scheduler pair.

Every stock IRQ handler ends with FUN_0e075880 (drain the pending callback
list that owns the RF TX ring drain) and FUN_0e0753c0 (pend PendSV when the
kernel quanta diverge). The W256 takeover ISR was the only vector in the
image that skipped the pair; on wireless the SPI END fires 4-8 times per
125 us tick and the RF send ring backed up, so the motion callback kept
accumulating into 0x2300e044/e042 (merged host deltas). W258 inlines the
stock pair after the interrupted-context push and keeps the SPI END IPR at
0x20 on BOTH transports (W257's wireless stock-priority branch reverted).
"""
from fixture258 import *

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
    # 0) image shape: IRQ421 vector -> hw_isr; body starts push/bl pump/bl poke.
    import struct as _s
    vec = 0x0e067000 + 4 * (16 + 421)
    assert im.u32(vec) == (b.symbols['hw_isr'] | 1)
    assert im.get(b.symbols['hw_isr'], 2).hex() == '7fb5'  # push {r0-r6,lr} T1
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    d = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    rows = list(d.disasm(im.get(b.symbols['hw_isr'], 12), b.symbols['hw_isr']))
    assert [(r.mnemonic, r.op_str) for r in rows[:3]] == [
        ('push', '{r0, r1, r2, r3, r4, r5, r6, lr}'),
        ('bl', f'#{PUMP:#x}'), ('bl', f'#{POKE:#x}')], rows[:3]
    # 1) wiring: both kicks are entered on every active END, wired + wireless.
    for rf in (0, 1):
        with Arm(im, layout=S.LAYOUT) as m:
            init_hw(m)
            arm_both(m, rf)
            hits = []
            m.stub(PUMP, effect=lambda c: hits.append('p'))
            m.stub(POKE, effect=lambda c: hits.append('k'))
            for i in range(3):
                cycle(m, b, 164, markers=(190 + i, 191 + i))
            assert hits.count('p') >= 12 and hits.count('k') >= 12, (rf, len(hits))
            cases += 1
    # 2) real pump behaviour: a pending callback list node is drained and the
    #    flag cleared by the takeover END path, both transports.
    for rf in (0, 1):
        with Arm(im, layout=S.LAYOUT) as m:
            init_hw(m)
            arm_both(m, rf)
            node = PROBE_NODE
            m.uc.mem_write(PUMP_LIST, node.to_bytes(4, 'little'))
            # FUN_0e074d4c only walks the list when the state word bit0 is set;
            # the walker also dereferences *(0x2300d470) as the callback arg.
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
    # 3) real poke behaviour: divergent kernel quanta pend PendSV via ICSR.
    for rf in (0, 1):
        with Arm(im, layout=S.LAYOUT) as m:
            init_hw(m)
            arm_both(m, rf)
            m.uc.mem_write(KERNEL + 0x18, (7).to_bytes(4, 'little'))
            m.uc.mem_write(KERNEL + 8, bytes(4))
            m.put32(ICSR, m.u32(ICSR) & ~0x10000000)
            cycle(m, b, 164, markers=(190, 191))
            assert m.u32(ICSR) & 0x10000000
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
    #    restored on stop (W257 wireless branch reverted).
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
    # 6) schema 0x0246 on the page 8 reply (wired and wireless relay).
    for rf in (0, 1):
        with Arm(im, layout=S.LAYOUT) as m:
            init_hw(m)
            arm_both(m, rf)
            reply = remote(m, 8) if rf else call(m, getpkt(8))
            assert reply[14:16] == b'\x46\x02', reply[14:16].hex()
            cases += 1
    # 7) pump/poke stock bytes untouched by the patcher.
    assert im.get(PUMP, 8).hex() == '10b5eff311846023'
    assert im.get(POKE, 8).hex() == '054b9a699b689a42'
    print('PASS', cases, 'W258 kick/priority/schema cases')


if __name__ == '__main__':
    main()
