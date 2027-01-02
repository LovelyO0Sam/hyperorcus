"""W277 pool reclaim: equivalence checks against W276.

W277 is a behavior-preserving reclaim generation (schema 0x0258):
branch narrowing, manual slimming, dispatcher merge, and a 64B
contiguous reclaim reserve. The one deliberate difference is the
producer merge branch encoding fix (W273/W274/W276 `bhs.w #merge`
is mis-encoded by Keystone and branches wild at depth>=2; W277
restores the intended merge). This test executes the built image:
getXY drain scenarios (as W276), producer depth>=2 merge, delivery
counters, schema, pool totals, and a normalized disassembly diff
against W276 showing only the expected blocks differ.
"""
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from pair import Arm, S


def firmware():
    b, im = firmware87.build(extended=277)
    free = [(a, z - a) for a, z in b.pools if z > a]
    total = sum(n for _, n in free)
    biggest = max(n for _, n in free)
    assert biggest >= 64, free
    print(f'pools total {total} max contiguous {biggest} '
          f'{[(hex(a), n) for a, n in free]}')

    Q, BUF, SAMPLE, HW = 0x2300DE70, 0x2300DE98, 0x2300E04C, 0x23024000
    DEST = 0x2300F000

    def run_get(m, slots, tokens, armed=3, read_slot=0, counter=0):
        nibbles = 0
        for i, ((dx, dy), tok) in enumerate(zip(slots, tokens)):
            slot = (read_slot + i) % 8
            m.put32(BUF + slot * 4, (dx & 0xFFFF) | ((dy & 0xFFFF) << 16))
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
        rc = m.run(b.symbols['getXY'], Q, DEST, 0xFFFFFFFF, 0xFFFFFFFF)
        dx, dy = struct.unpack("<hh", m.uc.mem_read(DEST, 4))
        return rc, dx, dy, m.u32(Q + 32), m.u32(Q + 24), \
            struct.unpack("<H", m.uc.mem_read(HW + 140, 2))[0], \
            m.byte(SAMPLE)

    with Arm(im, layout=S.LAYOUT) as m:
        rc, dx, dy, count, read, ctr, tok = run_get(
            m, [(10, 1), (20, 2), (30, 3), (40, 4)], [4, 4, 4, 4])
        assert (rc, dx, dy, count, ctr, tok) == (0, 100, 10, 0, 3, 4)
        assert read == BUF + 16
        rc, dx, dy, count, read, ctr, tok = run_get(
            m, [(10, 0), (20, 0), (30, 0), (40, 0)], [4, 4, 5, 5])
        assert (dx, count, ctr) == (30, 2, 1)
        m.put32(DEST, 0)
        rc = m.run(b.symbols['getXY'], Q, DEST, 0xFFFFFFFF, 0xFFFFFFFF)
        dx, dy = struct.unpack("<hh", m.uc.mem_read(DEST, 4))
        assert (rc, dx, m.u32(Q + 32), m.byte(SAMPLE)) == (0, 70, 0, 5)
        rc, dx, dy, count, read, ctr, tok = run_get(
            m, [(10, 0), (20, 0), (30, 0)], [4, 4, 4], armed=0)
        assert (dx, count, ctr) == (10, 2, 0)
        rc, dx, dy, count, read, ctr, tok = run_get(
            m, [(1, 0), (2, 0), (3, 0)], [6, 6, 6], read_slot=7)
        assert (dx, count, ctr, read) == (6, 0, 2, BUF + 8)
        rc, dx, dy, count, read, ctr, tok = run_get(
            m, [(30000, -30000), (30000, -30000)], [4, 4])
        assert (dx, dy) == (32767, -32768)
        rc, dx, dy, count, read, ctr, tok = run_get(
            m, [(7, 8)], [4], counter=9)
        assert (dx, dy, count, ctr) == (7, 8, 0, 9)

        # Producer depth>=2 merge (the encoding fix): spare XY at
        # HW+131, sample XY at sample+3, lift byte sample+1.
        sample = 0x2300F100
        m.uc.mem_write(HW + 128, bytes(16))
        m.uc.mem_write(HW + 131, struct.pack("<hh", 10, 20))
        m.uc.mem_write(HW + 136, struct.pack("<H", 7))
        m.uc.mem_write(sample, bytes([0xB7, 0, 0]) +
                       struct.pack("<hh", 1, 2))
        m.setreg('r4', HW)
        m.setreg('r5', sample)
        m.setreg('r6', 2)
        m.run(b.symbols['enqueue276'])
        dx, dy = struct.unpack("<hh", m.uc.mem_read(HW + 131, 4))
        ctr = struct.unpack("<H", m.uc.mem_read(HW + 136, 2))[0]
        assert (dx, dy, ctr) == (11, 22, 8), (dx, dy, ctr)
        # Lift sample must not merge.
        m.uc.mem_write(sample, bytes([0xB7, 8, 0]) +
                       struct.pack("<hh", 100, 100))
        m.setreg('r4', HW)
        m.setreg('r5', sample)
        m.setreg('r6', 3)
        m.run(b.symbols['enqueue276'])
        dx, dy = struct.unpack("<hh", m.uc.mem_read(HW + 131, 4))
        ctr = struct.unpack("<H", m.uc.mem_read(HW + 136, 2))[0]
        assert (dx, dy, ctr) == (11, 22, 8), (dx, dy, ctr)

        # Delivery page 4 slots 8/9 counters (as W276).
        packet = 0x2300D340
        m.uc.mem_write(HW + 136, struct.pack("<HH", 111, 222))
        m.uc.mem_write(HW + 140, struct.pack("<H", 333))
        m.setreg('r4', packet)
        m.run(b.symbols['delivery264'])
        assert m.u32(packet + 16 + 32) == 111 | (222 << 16)
        assert m.u32(packet + 16 + 36) & 0xFFFF == 333

    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    addr = b.symbols['hw167_okcommon']
    ins = list(Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
               .disasm(im.get(addr, 12), addr))
    assert ins[0].mnemonic == 'movw' and ins[0].op_str == 'r2, #0x258'
    print('PASS firmware277: drain merge/token-stop/disarmed/wrap/'
          'saturation, producer depth>=2 merge, delivery counters, '
          'schema 0x0258, pools >=64 contiguous')
    return b, im


def semantic_diff(b7, im7):
    """Normalized per-block disassembly diff W276 vs W277."""
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    b6, im6 = firmware87.build(extended=276)

    def norm(b, im, name):
        import re
        addr = b.symbols[name]
        size = [a['bytes'] for a in b.allocations
                if a['name'] == name][0]
        rows = list(md.disasm(im.get(addr, size), addr))
        # Literal pool words referenced by ldr [pc, #x] are data;
        # everything from the first literal on is pool/table data
        # in these blocks (.ltorg is always last).
        lit = []
        for i in rows:
            if i.mnemonic == 'ldr' and '[pc,' in i.op_str:
                off = int(i.op_str.split('#')[1].rstrip(']'), 0)
                lit.append((i.address + 4 + off) & ~3)
        if lit:
            rows = [i for i in rows if i.address < min(lit)]
        index = {i.address: n for n, i in enumerate(rows)}
        # Cross-block targets map to block name + instruction index
        # there, so address shifts and intra-block narrowing do not
        # register as semantic differences.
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
            op = i.op_str
            if i.mnemonic == 'ldr' and '[pc,' in op:
                off = int(op.split('#')[1].rstrip(']'), 0)
                word = im.u32((i.address + 4 + off) & ~3)
                # Table/base addresses shift with placement; name
                # the containing allocation instead of the address.
                named = [nm for lo, hi, nm in spans
                         if lo <= (word & ~1) < hi]
                op = op.split(',')[0] + (
                    f', =@{named[0]}' if named else f', ={word:#x}')
            elif i.mnemonic.startswith('b') or i.mnemonic in (
                    'cbz', 'cbnz', 'adr'):
                op = re.sub(r'#0x[0-9a-f]+',
                            lambda m: target(int(m.group(0)[1:], 0)), op)
            if i.mnemonic == 'nop':
                continue  # literal alignment padding
            out.append((i.mnemonic.removesuffix('.w').removesuffix('.n'), op))
        return out

    skip = {'body_reserve276', 'reclaim_reserve277', 'hw167_feedarm',
            'hw_page_route'}
    same, differ = [], []
    for a in b6.allocations:
        name = a['name']
        if name in skip or name not in b7.symbols:
            continue
        if name.startswith(('delta', 'registers', 'head', 'tail',
                            'leg240', 'hw_cc')):
            # Data tables: compare bytes directly.
            n6 = a['bytes']
            n7 = [x['bytes'] for x in b7.allocations
                  if x['name'] == name][0]
            ok = im6.get(b6.symbols[name], n6) == \
                im7.get(b7.symbols[name], n7)
        else:
            ok = norm(b6, im6, name) == norm(b7, im7, name)
        (same if ok else differ).append(name)
    print(f'semantic diff: {len(same)} blocks identical, '
          f'differing: {sorted(differ)}')
    # Branch-narrowed/alignment-shifted blocks (hw_arm_a,
    # delivery264, hw167_body, stamp210, ...) normalize identical;
    # only manual slimming, the dispatcher merge, the producer
    # encoding fix and the schema word actually differ.
    expected = {'motion_completion', 'motion_hard', 'getXY',
                'enqueue276', 'hw_start', 'hw_stop_c', 'hw167_b2',
                'hw167_okcommon'}
    unexpected = set(differ) - expected
    assert not unexpected, unexpected
    print('PASS semantic diff: only expected slimming/bugfix blocks '
          'differ')


if __name__ == '__main__':
    b, im = firmware()
    semantic_diff(b, im)
