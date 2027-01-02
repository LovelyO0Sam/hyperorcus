"""W279 pool reclaim: equivalence checks against W278.

W279 is a behavior-preserving reclaim generation (schema 0x025a):
branch narrowing with the cbz/cbnz matcher fixed, shared literal
pool entries, narrow memory encodings, the merged dispatcher, and
the 64B reclaim reserve held to the end of the build. This test
executes both the W278 and W279 images under Unicorn on the same
scenarios (gate schedule, guard late-skip, delivery counters,
getXY drain-merge, producer merge, consumer, dispatcher reject /
feed-fail, arm_a early failure, stop_c teardown writes) and
requires identical observable results, then runs a normalized
per-block disassembly diff showing only the expected blocks
differ (merged dispatcher, schema word).
"""
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
import recipe278
from pair import Arm, S

HW = 0x23024000
TIMER = 0x5F9A3000
CC3, CC4, CAPTURE = TIMER + 0x54C, TIMER + 0x550, TIMER + 0x554


def scenarios(b, im):
    """Run the shared scenario set on one image; return observables."""
    out = {}
    Q, BUF, SAMPLE = 0x2300DE70, 0x2300DE98, 0x2300E04C
    DEST = 0x2300F000
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(TIMER, 0x1000)
        m.uc.mem_map(0x5F938000, 0x1000)   # GPIO
        m.uc.mem_map(0x5F9A1000, 0x1000)   # DPPIC
        m.uc.mem_map(0xE000E000, 0x1000)   # NVIC

        # Gate schedule wrapper (gate-only): compares + phase2 +
        # close counter, vote state untouched.
        m.uc.mem_write(HW + 40, bytes(range(16)))
        m.put32(HW + 116, 41)
        m.setreg('r0', 1)
        m.setreg('r2', 91)
        m.setreg('r4', HW)
        m.run(b.symbols['edge278'])
        out['gate'] = (m.u32(CC3), m.u32(CC4), m.reg('r3'),
                       m.u32(HW + 116),
                       bytes(m.uc.mem_read(HW + 40, 16)))

        # Guard: on-time pass, gate late-skip (close and release),
        # continuous release-ASAP.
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
            return m.reg('r3'), skip, m.u32(CC3), m.u32(CC4)

        out['guard'] = (guard(2, 200), guard(3, 300), guard(2, 260),
                        guard(3, 380), guard(3, 380, gate=False))

        # Delivery page 4 counter slots.
        packet = 0x2300D340
        m.uc.mem_write(HW + 136, struct.pack('<HH', 111, 222))
        m.uc.mem_write(HW + 140, struct.pack('<H', 333))
        m.setreg('r4', packet)
        m.run(b.symbols['delivery264'])
        out['delivery'] = (m.u32(packet + 16 + 32),
                           m.u32(packet + 16 + 36) & 0xFFFF)

        # getXY drain-merge scenarios (as W276/W277).
        def run_get(slots, tokens, armed=3, read_slot=0, counter=0):
            nibbles = 0
            for i, ((dx, dy), tok) in enumerate(zip(slots, tokens)):
                slot = (read_slot + i) % 8
                m.put32(BUF + slot * 4,
                        (dx & 0xFFFF) | ((dy & 0xFFFF) << 16))
                nibbles |= tok << ((BUF + slot * 4) & 28)
            m.put32(0x2300E048, nibbles)
            m.uc.mem_write(SAMPLE, b"\0")
            m.put32(Q, Q)
            m.put32(Q + 8, 4)
            m.put32(Q + 12, 8)
            m.put32(Q + 16, BUF)
            m.put32(Q + 20, BUF + 32)
            m.put32(Q + 24, BUF + read_slot * 4)
            m.put32(Q + 28, BUF + ((read_slot + len(slots)) % 8) * 4)
            m.put32(Q + 32, len(slots))
            m.uc.mem_write(HW, bytes([armed]))
            m.uc.mem_write(HW + 140, struct.pack("<H", counter))
            m.put32(DEST, 0)
            rc = m.run(b.symbols['getXY'], Q, DEST,
                       0xFFFFFFFF, 0xFFFFFFFF)
            dx, dy = struct.unpack("<hh", m.uc.mem_read(DEST, 4))
            return (rc, dx, dy, m.u32(Q + 32), m.u32(Q + 24),
                    struct.unpack("<H",
                                  m.uc.mem_read(HW + 140, 2))[0],
                    m.byte(SAMPLE))

        out['getxy'] = (
            run_get([(10, 1), (20, 2), (30, 3), (40, 4)], [4, 4, 4, 4]),
            run_get([(10, 0), (20, 0), (30, 0), (40, 0)], [4, 4, 5, 5]),
            run_get([(10, 0), (20, 0), (30, 0)], [4, 4, 4], armed=0),
            run_get([(1, 0), (2, 0), (3, 0)], [6, 6, 6], read_slot=7),
            run_get([(30000, -30000), (30000, -30000)], [4, 4]),
            run_get([(7, 8)], [4], counter=9))

        # Producer depth>=2 merge and lift no-merge.
        sample = 0x2300F100
        m.uc.mem_write(HW + 128, bytes(16))
        m.uc.mem_write(HW + 131, struct.pack("<hh", 10, 20))
        m.uc.mem_write(HW + 136, struct.pack("<H", 7))
        prod = []
        for lift in (0, 8):
            m.uc.mem_write(sample, bytes([0xB7, lift, 0]) +
                           struct.pack("<hh", 1, 2))
            m.setreg('r4', HW)
            m.setreg('r5', sample)
            m.setreg('r6', 2)
            m.run(b.symbols['enqueue276'])
            prod.append(struct.unpack(
                "<hhH", m.uc.mem_read(HW + 131, 6)))
        out['producer'] = tuple(prod)

        # Consumer: valid slot, then spare-slot promotion.
        cons = []
        for depth in (1, 2):
            m.uc.mem_write(HW + 88, struct.pack("<II", 0x707, 0x1234))
            m.uc.mem_write(HW + 104, bytes([depth]))
            m.uc.mem_write(HW + 128, struct.pack("<II", 0x807, 0x5678))
            m.setreg('r4', HW)
            m.run(b.symbols['dequeue276'])
            cons.append((m.byte(HW + 104),
                         bytes(m.uc.mem_read(HW + 88, 8))))
        out['consumer'] = tuple(cons)

        # Dispatcher: body3 reject ([packet+8] == 0) and feed-arm
        # failure (magic ok, arm returns 0 on tick-rate mismatch)
        # both land on the reject reply (r0=0, r1=163 in packet).
        disp = []
        for word8, magic, kind in ((0, 0x7F5A, 0x16),
                                   (1, 0x7F5A, 0x16),
                                   (1, 0x7F54, 0x96)):
            m.uc.mem_write(packet, bytes(64))
            m.put32(packet + 8, word8)
            m.uc.mem_write(packet + 12, struct.pack('<H', magic))
            m.uc.mem_write(0x2300E1EF, b'\x00')  # TICKS != 8: arm fails
            # Reply frame: pop.w {r0-r7,r12,pc} from the stack.
            frame = [0] * 8 + [0, S.LAYOUT.stop | 1]
            for i, v in enumerate(frame):
                m.put32(S.LAYOUT.stack - 40 + 4 * i, v)
            m.setreg('sp', S.LAYOUT.stack - 40)
            m.setreg('r4', packet)
            m.setreg('r5', kind)
            entry = b.symbols.get('hw167_body3', b.symbols['hw167_b2'])
            m.uc.emu_start(entry | 1,
                           S.LAYOUT.stop, count=20000)
            disp.append((m.byte(packet + 3), m.byte(packet),
                         m.reg('pc') == S.LAYOUT.stop))
        out['dispatcher'] = tuple(disp)

        # arm_a early failure: magic mismatch -> status 1, return 0.
        m.uc.mem_write(HW, bytes(128))
        rc = m.run(b.symbols['hw_arm_a'])
        out['arm_a_fail'] = (rc, m.byte(HW + 3))

        # stop_c teardown writes (GPIO/DPPIC/NVIC/busy/diag wipe).
        m.uc.mem_write(HW, bytes([3, 2]) + bytes(126))
        m.uc.mem_write(HW + 2, bytes([5]))
        m.put32(HW + 56, 0xDEADBEEF)
        m.put32(HW + 84, 0xDEADBEEF)
        m.uc.mem_write(0x2300E1EC, b'\x01')
        m.uc.mem_write(0x2300DF78, b'\x01')
        rc = m.run(b.symbols['hw_stop_c'])
        out['stop_c'] = (rc, m.u32(0x5F938004), m.u32(0x5F9A1508),
                         m.u32(0xE000E2B4), m.byte(0x2300E1EC),
                         m.byte(0x2300DF78), m.u32(HW + 56),
                         m.u32(HW + 84), m.byte(HW), m.byte(HW + 1))
    return out


def firmware():
    b9, im9 = firmware87.build(extended=279)
    free = [(a, z - a) for a, z in b9.pools if z > a]
    total = sum(n for _, n in free)
    biggest = max(n for _, n in free)
    print(f'pools total {total} max contiguous {biggest} '
          f'{[(hex(a), n) for a, n in free]}')
    assert biggest >= 64, free
    assert total > 32, free

    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    addr = b9.symbols['hw167_okcommon']
    ins = list(Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
               .disasm(im9.get(addr, 12), addr))
    assert ins[0].mnemonic == 'movw' and ins[0].op_str == 'r2, #0x25a'

    b8, im8 = firmware87.build(extended=278)
    got8, got9 = scenarios(b8, im8), scenarios(b9, im9)
    for key in got8:
        assert got8[key] == got9[key], (key, got8[key], got9[key])
    print('PASS differential Unicorn W278 vs W279: gate schedule, '
          'guard late-skip vs continuous ASAP, delivery, getXY '
          'drain, producer merge, consumer, dispatcher, arm_a '
          'failure, stop_c teardown; schema 0x025a, pools '
          f'{total}B/{biggest}B')
    return b8, im8, b9, im9


def semantic_diff(b8, im8, b9, im9):
    """Normalized per-block disassembly diff W278 vs W279."""
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)

    def norm(b, im, name):
        import re
        addr = b.symbols[name]
        size = [a['bytes'] for a in b.allocations
                if a['name'] == name][0]
        rows = list(md.disasm(im.get(addr, size), addr))
        lit = []
        for i in rows:
            if i.mnemonic == 'ldr' and '[pc,' in i.op_str:
                off = int(i.op_str.split('#')[1].rstrip(']'), 0)
                lit.append((i.address + 4 + off) & ~3)
        if lit:
            rows = [i for i in rows if i.address < min(lit)]
        index = {i.address: n for n, i in enumerate(rows)}
        spans = []
        for a in sorted(b.allocations, key=lambda x: x['bytes']):
            a_addr = int(a['address'], 16)
            spans.append((a_addr, a_addr + a['bytes'], a['name']))

        def target(tgt):
            if tgt in index:
                return f'#self[{index[tgt]}]'
            for lo, hi, nm in spans:
                if lo <= tgt < hi:
                    rows2 = list(md.disasm(im.get(lo, hi - lo), lo))
                    idx = {i.address: n for n, i in enumerate(rows2)}
                    return f'#{nm}[{idx.get(tgt, tgt - lo)}]'
            return f'#{tgt:#x}'

        out = []
        for i in rows:
            mn = i.mnemonic.removesuffix('.w').removesuffix('.n')
            op = i.op_str
            if mn == 'ldr' and '[pc,' in op:
                off = int(op.split('#')[1].rstrip(']'), 0)
                word = im.u32((i.address + 4 + off) & ~3)
                named = [nm for lo, hi, nm in spans
                         if lo <= (word & ~1) < hi]
                op = op.split(',')[0] + (
                    f', =@{named[0]}' if named else f', ={word:#x}')
            elif mn.startswith('b') or mn in ('cbz', 'cbnz', 'adr'):
                op = re.sub(r'#0x[0-9a-f]+',
                            lambda m: target(int(m.group(0)[1:], 0)), op)
            elif mn == 'mov' and op.endswith(', #-1'):
                mn, op = 'ldr', f'{op.split(",")[0]}, =0xffffffff'
            elif mn in ('uxtb', 'uxth'):
                mask = 0xFF if mn == 'uxtb' else 0xFFFF
                mn, op = 'and', f'{op}, #{mask:#x}'
            if mn == 'nop':
                continue
            out.append((mn, op))
        return out

    skip = {'body_reserve276', 'reclaim_reserve277',
            'hw167_feed278', 'hw167_body3'}
    same, differ = [], []
    for a in b8.allocations:
        name = a['name']
        if name in skip or name not in b9.symbols:
            continue
        if name.startswith(('delta', 'registers', 'head', 'tail',
                            'leg240', 'hw_cc')):
            n8 = a['bytes']
            n9 = [x['bytes'] for x in b9.allocations
                  if x['name'] == name][0]
            ok = im8.get(b8.symbols[name], n8) == \
                im9.get(b9.symbols[name], n9)
        else:
            ok = norm(b8, im8, name) == norm(b9, im9, name)
        (same if ok else differ).append(name)
    print(f'semantic diff: {len(same)} blocks identical, '
          f'differing: {sorted(differ)}')
    # Only the merged dispatcher (hw167_b2, plus hw167_body whose
    # branch target renames body3 -> the merged b2) and the schema
    # word may differ; branch narrowing, shared literals and
    # narrow encodings all normalize identical.
    expected = {'hw167_b2', 'hw167_body', 'hw167_okcommon'}
    unexpected = set(differ) - expected
    assert not unexpected, unexpected
    print('PASS semantic diff: only merged dispatcher and schema '
          'word differ')


if __name__ == '__main__':
    semantic_diff(*firmware())
