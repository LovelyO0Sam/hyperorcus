"""W288 dispatcher page extraction fix: Unicorn route tracing.

W282-W287 b2 compared packet+12 against magic+10 without
subtracting the magic, so r7 held magic+page and every
downstream page compare (run 8/9/15, get_tail 4, get_cfg /
run_tail 8) missed: GET page4/page8 hit the reject tail,
SET page8/9/15 fell through to the stock pass path, only
the page10 feed route worked. W288 restores the subtraction
(+2B in b2, absorbed by the pool tail).
"""
import hashlib
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from pair import Arm, S
from unicorn import UC_HOOK_CODE

PACKET = 0x2300D340
HW = 0x23024000


def route(mm, bb, page, kind, word8=1):
    rev = {v: k for k, v in bb.symbols.items()}
    mm.uc.mem_write(PACKET, bytes(64))
    mm.uc.mem_write(HW, bytes(256))
    mm.put32(PACKET + 8, word8)
    mm.uc.mem_write(PACKET + 12, struct.pack('<H', 0x7F50 + page))
    mm.uc.mem_write(PACKET + 14, bytes([20, 91, 0, 0, 0]))
    frame = [0] * 8 + [0, S.LAYOUT.stop | 1]
    for i, v in enumerate(frame):
        mm.put32(S.LAYOUT.stack - 40 + 4 * i, v)
    mm.setreg('sp', S.LAYOUT.stack - 40)
    mm.setreg('r4', PACKET)
    mm.setreg('r5', kind)
    mm.setreg('r7', 0xDEAD)
    seen = []

    def hook(uc, addr, size, _):
        name = rev.get(addr & ~1)
        if name and (not seen or seen[-1] != name):
            seen.append(name)

    h = mm.uc.hook_add(UC_HOOK_CODE, hook)
    err = None
    try:
        mm.uc.emu_start(bb.symbols['hw167_b2'] | 1,
                        S.LAYOUT.stop, count=40000)
    except Exception as e:
        err = str(e)
    mm.uc.hook_del(h)
    schema = struct.unpack('<H', mm.uc.mem_read(PACKET + 14, 2))[0]
    return seen, (mm.byte(PACKET), mm.byte(PACKET + 3)), schema, err


def main():
    b, im = firmware87.build(extended=288)
    b0, im0 = firmware87.build(extended=287)
    free = [(a, z - a) for a, z in b.pools if z > a]
    total = sum(n for _, n in free)
    biggest = max(n for _, n in free)
    assert (total, biggest) == (23, 8), (total, biggest, free)
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    addr = b.symbols['hw167_okcommon']
    ins = list(md.disasm(im.get(addr, 12), addr))
    assert ins[0].op_str == 'r2, #0x263', ins[0].op_str
    addr = b.symbols['hw167_b2']
    n = [x['bytes'] for x in b.allocations
         if x['name'] == 'hw167_b2'][0]
    assert n == 36, n
    ops = [(i.mnemonic, i.op_str) for i in md.disasm(im.get(addr, n), addr)]
    assert ('subs', 'r7, r7, r1') in ops, ops
    assert ('cmp', 'r7, #0xa') in ops, ops
    with Arm(im, layout=S.LAYOUT) as m, Arm(im0, layout=S.LAYOUT) as m0:
        for mm in (m, m0):
            for base in (0x5F9A3000, 0x5F938000, 0x5F9A1000,
                         0x5F9A5000, 0xE000E000, HW):
                try:
                    mm.uc.mem_map(base, 0x1000)
                except Exception:
                    pass
        # W288: every dispatcher page routes again.
        seen, reply, schema, err = route(m, b, 4, 0x96)
        assert err is None and reply == (160, 58) and schema == 0x263
        assert 'delivery264' in seen and 'hw167_fail' not in seen, seen
        seen, reply, schema, err = route(m, b, 8, 0x96)
        assert err is None and reply == (160, 58) and schema == 0x263
        assert 'cfg_get8' in seen and 'hw167_fail' not in seen, seen
        seen, reply, schema, err = route(m, b, 8, 0x16)
        assert err is None and reply == (160, 10) and schema == 0x263
        assert 'cfg_set8' in seen and 'hw167_pass' not in seen, seen
        seen, reply, schema, err = route(m, b, 9, 0x16)
        assert err is None and reply == (160, 10) and schema == 0x263
        assert 'hw_sensor_reinit' in seen, seen
        # Page15 reaches the stop/reinit tail (the harness then
        # faults on an unmapped peripheral write inside stop_c,
        # after the route decision under test).
        seen, reply, schema, err = route(m, b, 15, 0x16)
        assert 'hw167_run_tail' in seen and 'hw_sensor_reinit' in seen, seen
        assert 'hw167_pass' not in seen, seen
        # Feed route and rejects unchanged.
        seen, reply, schema, err = route(m, b, 10, 0x16)
        assert err is None and reply == (163, 0) and 'hw_start' in seen, seen
        seen, reply, schema, err = route(m, b, 3, 0x96)
        assert err is None and reply == (163, 0)
        assert 'hw167_fail' in seen and 'delivery264' not in seen, seen
        seen, reply, schema, err = route(m, b, 8, 0x16, word8=0)
        assert err is None and reply == (163, 0)
        assert seen == ['hw167_b2', 'hw167_fail', 'hw167_reply'], seen
        # W287 contrast: GET pages reject, SET pages pass to stock.
        for page in (4, 8):
            seen, reply, schema, err = route(m0, b0, page, 0x96)
            assert reply == (163, 0) and 'hw167_fail' in seen, (page, seen)
            assert 'delivery264' not in seen and 'cfg_get8' not in seen
        for page in (8, 9, 15):
            seen, reply, schema, err = route(m0, b0, page, 0x16)
            assert 'hw167_pass' in seen and 'cfg_set8' not in seen, (page, seen)
        print('PASS dispatcher: W288 GET4/GET8/SET8/SET9/SET15 '
              'route, feed/reject unchanged; W287 contrast '
              'GET reject + SET stock pass; schema 0x0263, '
              f'pools {total}B/{biggest}B')
    for ext in (253, 269, 274, 276, 277, 278, 279, 280, 281, 282,
                283, 284, 285, 286, 287):
        bb, _ = firmware87.build(extended=ext)
        tmp = LAB / f'.rebuild{ext}.hex'
        bb.write(tmp)
        got = hashlib.sha256(tmp.read_bytes()).hexdigest()
        want = hashlib.sha256(
            (LAB.parent / f'W{ext}-LAB' / f'W{ext}.hex').read_bytes()
        ).hexdigest()
        tmp.unlink()
        assert got == want, (ext, got, want)
        print(f'PASS historical W{ext} rebuild byte-identical {got[:12]}')


if __name__ == '__main__':
    main()
