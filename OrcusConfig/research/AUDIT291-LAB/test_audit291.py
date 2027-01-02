"""AUDIT291 consolidated adversarial audit on W291.

Branch-target and push/pop scans (W290 cbz truncation
and W291 edge pop classes), cfg_set8/drain/controller/
gate model sweeps. No firmware change.
"""
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from pair import Arm, S

HW = 0x23024000
TIMER = 0x5F9A3000
PACKET = 0x2300D340


def scans(b, im):
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    conds = {'beq', 'bne', 'bhs', 'blo', 'bmi', 'bpl', 'bvs', 'bvc',
             'bhi', 'bls', 'bge', 'blt', 'bgt', 'ble', 'cbz', 'cbnz'}
    # Literal pools desync linear disassembly in these blocks;
    # their branch targets were inspected manually in audit.
    allow_mid = {'hw_sync_enter', 'hw_sensor_reinit'}
    flagged = []
    for a in b.allocations:
        addr = int(a['address'], 16)
        n = a['bytes']
        ins = list(md.disasm(im.get(addr, n), addr))
        by = {i.address: (k, i) for k, i in enumerate(ins)}
        for i in ins:
            if i.mnemonic in conds and '#' in i.op_str:
                t = int(i.op_str.split('#')[1], 16)
                if addr <= t < addr + n and t not in by \
                        and a['name'] not in allow_mid:
                    flagged.append((a['name'], hex(i.address),
                                    i.mnemonic, hex(t)))
        # Push/pop balance: first push set vs pop sets.
        pushes = [i.op_str for i in ins if i.mnemonic.startswith('push')]
        pops = [i.op_str for i in ins if i.mnemonic.startswith('pop')]
        if pushes and pops:
            def regs(s):
                return set(s.strip('{}').replace(' ', '').split(','))
            first = regs(pushes[0])
            nested = [regs(x) for x in pushes[1:]]
            for p in pops:
                if regs(p) in nested:
                    continue
                pr = regs(p)
                # pop pc matches push lr; pop lr is tail entry.
                norm = (pr - {'pc'}) | ({'lr'} if 'pc' in pr else set())
                if norm != first and 'lr' not in pr:
                    flagged.append((a['name'], 'pushpop',
                                    pushes[0], p))
    assert not flagged, flagged
    print('PASS branch-target + push/pop scans, no truncation/'
          'imbalance flags outside allowlist')


def cfg_sweep(m, b):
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
    cases = 0
    for phase in (0, 20, 124, 125, 127, 128, 148, 252, 253, 255):
        for period in (0, 79, 80, 91, 105, 106, 127, 128, 207,
                       208, 219, 233, 234, 255):
            for gain in (0, 1, 4, 5, 7, 8, 24, 252, 255):
                for legacy, high in ((0, 0), (0x10, 4), (0x0c, 0),
                                     (0xc0, 0), (0x03, 0), (0, 5)):
                    for state in (0, 3):
                        m.uc.mem_write(HW, bytes(256))
                        m.uc.mem_write(HW, bytes([state]))
                        m.uc.mem_write(HW + 160,
                                       struct.pack('<H', legacy | high << 8))
                        m.uc.mem_write(PACKET, bytes(64))
                        m.uc.mem_write(PACKET + 14,
                                       bytes([phase, period, gain,
                                              legacy, high]))
                        m.setreg('r4', PACKET)
                        m.run(b.symbols['cfg_set8'])
                        assert m.reg('r0') == model(
                            phase, period, gain, legacy, high, state), \
                            (phase, period, gain, legacy, high, state)
                        cases += 1
    print(f'PASS cfg_set8 model sweep {cases} cases')


def drain_sweep(m, b):
    Q, BUF, SAMPLE, DEST = 0x2300DE70, 0x2300DE98, 0x2300E04C, 0x2300F000
    cases = 0
    for armed in (0, 3):
        for read_slot in range(8):
            for n in range(1, 9):
                for tokens in ([4] * n, [4, 5] * 4, [5] * n):
                    tokens = tokens[:n]
                    slots = [(1000 * i - 3000, 3000 - 1000 * i)
                             for i in range(n)]
                    nibbles = 0
                    for i, ((dx, dy), tok) in enumerate(zip(slots, tokens)):
                        slot = (read_slot + i) % 8
                        m.put32(BUF + slot * 4,
                                (dx & 0xFFFF) | ((dy & 0xFFFF) << 16))
                        nibbles |= tok << ((BUF + slot * 4) & 28)
                    m.put32(0x2300E048, nibbles)
                    m.uc.mem_write(SAMPLE, b'\0')
                    m.put32(Q, Q); m.put32(Q + 8, 4); m.put32(Q + 12, 8)
                    m.put32(Q + 16, BUF); m.put32(Q + 20, BUF + 32)
                    m.put32(Q + 24, BUF + read_slot * 4)
                    m.put32(Q + 28, BUF + ((read_slot + n) % 8) * 4)
                    m.put32(Q + 32, n)
                    m.uc.mem_write(HW, bytes([armed]))
                    m.uc.mem_write(HW + 140, struct.pack('<H', 65535))
                    m.put32(DEST, 0)
                    rc = m.run(b.symbols['getXY'], Q, DEST,
                               0xFFFFFFFF, 0xFFFFFFFF)
                    dx, dy = struct.unpack(
                        '<hh', m.uc.mem_read(DEST, 4))
                    want_dx, want_dy = slots[0]
                    merged = 0
                    if armed == 3:
                        for (x, y), tok in zip(slots[1:], tokens[1:]):
                            if tok != tokens[0]:
                                break
                            want_dx = max(-32768, min(32767, want_dx + x))
                            want_dy = max(-32768, min(32767, want_dy + y))
                            merged += 1
                    assert rc == 0 and (dx, dy) == (want_dx, want_dy)
                    assert m.u32(Q + 32) == n - 1 - merged
                    assert struct.unpack(
                        '<H', m.uc.mem_read(HW + 140, 2))[0] == \
                        (65535 + merged) & 0xFFFF
                    cases += 1
    print(f'PASS drain-merge model sweep {cases} cases')


def main():
    b, im = firmware87.build(extended=291)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    scans(b, im)
    with Arm(im, layout=S.LAYOUT) as m:
        for base in (TIMER, 0x5F938000, 0x5F9A1000, 0x5F9A5000,
                     0xE000E000, 0x2FC0E000):
            try:
                m.uc.mem_map(base, 0x1000)
            except Exception:
                pass
        cfg_sweep(m, b)
        drain_sweep(m, b)


if __name__ == '__main__':
    main()
