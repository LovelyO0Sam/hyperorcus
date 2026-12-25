"""Deeper read-only probing of ORCUS 0.0.1.9 mouse / Crystal 8K CPURAD images.

Loads the stock HEX images via the SuperLamzu staging tree (read-only) and
provides disassembly / xref / literal-scan helpers. No firmware is written.
"""
import sys, struct
from pathlib import Path
ROOT = Path(r'D:/code/ViperV4Pro-OpenConfig/OrcusConfig')
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'bin/source'))
from superlamzu.hexfile import Image
from ORCUS import sensor, receiver
from capstone import *
cs = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
cs.skipdata = True


def load(name, copies):
    f = Image(next((ROOT / 'bin/source/firmware/ORCUS' / name).glob('*capurad*.hex')))
    return [(f.base, f.data)] + [(d, f.get(s, n)) for s, d, n in copies]


m = load('mouse', sensor.COPIES)
r = load('receiver', receiver.LAYOUT.copies)
IMAGES = {'mouse': m, 'receiver': r}


def get(img, a, n):
    for b, data in img:
        if b <= a < b + len(data):
            return bytes(data[a - b:a - b + n])
    return b''


def u(img, a):
    return int.from_bytes(get(img, a, 4), 'little')


def hx(img, a, n=64):
    return get(img, a, n).hex()


def dis(img, a, n=100, literal=True):
    out = []
    for pc, size, op, args in cs.disasm_lite(get(img, a, n), a):
        extra = ''
        if literal and '[pc, #' in args and op.startswith('ldr'):
            t = (pc + 4 & ~3) + int(args.split('#')[1].split(']')[0], 0)
            extra = ' ; lit %08x -> %08x' % (t, u(img, t))
        out.append('%08x %-8s %s%s' % (pc, op, args, extra))
    return out


def show(img, a, n=100):
    print('\n'.join(dis(img, a, n)))


def words(img, lo, hi=None):
    """All aligned words whose value lies in [lo,hi] (constant/literal scan)."""
    hi = hi or lo
    res = []
    for b, data in img:
        for i, (v,) in enumerate(struct.iter_unpack('<I', data[:len(data) // 4 * 4])):
            if lo <= v <= hi:
                res.append((b + i * 4, v))
    return res


def movw_movt(img, targets):
    """Find movw/movt immediate pairs that build a target constant."""
    res = []
    for b, data in img:
        pending = {}
        for pc, size, op, args in cs.disasm_lite(data, b):
            if op in ('movw', 'mov', 'movs') and '#' in args:
                try:
                    val = int(args.split('#')[1].split(',')[0].split(']')[0], 0)
                    pending[(args.split(',')[0].strip())] = (pc, val & 0xffff)
                except ValueError:
                    pass
            elif op == 'movt' and '#' in args:
                reg = args.split(',')[0].strip()
                try:
                    high = int(args.split('#')[1].split(',')[0], 0)
                    if reg in pending:
                        pc0, low = pending[reg]
                        val = (high << 16) | low
                        if val in targets:
                            res.append((pc0, pc, val))
                except ValueError:
                    pass
    return res


def branches(img, targets):
    res = []
    for b, data in img:
        for pc, size, op, args in cs.disasm_lite(data, b):
            if op.startswith(('bl', 'b.w', 'b', 'cb', 'it')) and args.startswith('#'):
                try:
                    t = int(args[1:], 0)
                except ValueError:
                    continue
                if t in targets:
                    res.append((pc, op, t))
    return res


def literal_xrefs(img, targets):
    res = []
    for b, data in img:
        for pc, size, op, args in cs.disasm_lite(data, b):
            if '[pc, #' in args and op.startswith('ldr'):
                t = (pc + 4 & ~3) + int(args.split('#')[1].split(']')[0], 0)
                if u(img, t) in targets:
                    res.append((pc, op, args, u(img, t)))
    return res


def reads_of(img, lo, hi=None):
    """Find ldrb/ldrh/ldr with immediate offset whose base is a known constant.

    Heuristic: report literal loads pointing into [lo,hi] and movw/movt builds.
    """
    hi = hi or lo
    return literal_xrefs(img, set(range(lo, hi + 1))) if hi - lo < 64 else []

if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('cmd')
    p.add_argument('args', nargs='*')
    a = p.parse_args()
    img = IMAGES[a.args[0]]
    if a.cmd == 'dis':
        show(img, int(a.args[1], 0), int(a.args[2], 0) if len(a.args) > 2 else 100)
    elif a.cmd == 'hx':
        print(hx(img, int(a.args[1], 0), int(a.args[2], 0) if len(a.args) > 2 else 64))
    elif a.cmd == 'words':
        lo = int(a.args[1], 0); hi = int(a.args[2], 0) if len(a.args) > 2 else lo
        for x, v in words(img, lo, hi): print('%08x %08x' % (x, v))
    elif a.cmd == 'branches':
        for x in branches(img, {int(v, 0) for v in a.args[1:]}): print(x)
    elif a.cmd == 'lits':
        for x in literal_xrefs(img, {int(v, 0) for v in a.args[1:]}): print(x)
