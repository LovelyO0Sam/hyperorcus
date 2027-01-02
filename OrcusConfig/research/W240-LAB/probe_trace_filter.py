"""Offline only: dump the post-callback delivery paths for a nonzero vs a
zero-delta beat, annotated with builder symbols, to locate the USB send skip.

Run in a fresh Python process with the project dependencies:
    cd OrcusConfig/research/W240-LAB
    python -B probe_trace_filter.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import test240 as t
import build240 as B
from test210 import Arm, S, HW, SPIM, call, setpkt, drain, rx
import phase_motion_queue_candidate as q
from unicorn import UC_HOOK_CODE

b, im = B.build()
syms = sorted(((a, n) for n, a in b.symbols.items()))

def sym(a):
    best = ''
    for addr, name in syms:
        if addr <= a < addr + 0x400:
            best = f'{name}+{a - addr:#x}'
            break
    return best

with Arm(im, layout=S.LAYOUT) as m:
    t.init_hw(m, 0x07)
    q.init(m, (4, 8)); q.configure(m, 0, 0, 8)
    for fn in (0xe07d320, 0xe07d360):
        m.run(fn)
    m.uc.mem_write(0x2300e708, b'\1'); m.uc.mem_write(0x2300e6f8, b'\2'); m.uc.mem_write(0x2300bb8c, b'\0')
    sent = []
    m.stub(0xe08583c, effect=lambda c: sent.append(c.reg('r1')) or 0)
    r = call(m, setpkt(0x7f5a)); assert r[0] == 0xa0 and r[3] == 10
    isr = b.symbols['hw_isr']

    def irq(amt=None):
        if amt is None:
            amt = 7 if m.byte(HW + 1) == 0 else 2
        m.put32(SPIM + 0x70c, amt); m.put32(SPIM + 0x744, amt); m.put32(SPIM + 0x108, 1)
        m.run(isr); drain(m, b)

    m.ends.add(0xe07efbe)

    def trace_beat(payload):
        path = []
        def hook(uc, address, size, ud):
            path.append(address)
        h = m.add_hook(UC_HOOK_CODE, hook)
        m.uc.mem_write(rx, bytes(payload)); irq(7)
        if m.byte(HW + 1): irq()
        base = len(sent)
        m.run(q.THREAD, count=4000000)
        return path, base

    p1, b1 = trace_beat([0, 0x80, 0xb7, 3, 0, 0, 0])
    p0, b0 = trace_beat([0, 0x80, 0xb7, 0, 0, 0, 0])
    out = Path(__file__).with_name('trace_paths.txt')
    with out.open('w') as f:
        f.write(f'nonzero beat: sends={len(sent) - b1} path={len(p1)}\n')
        for a in p1:
            f.write(f'nz {a:#x} {sym(a)}\n')
        f.write(f'zero beat: sends={len(sent) - b0} path={len(p0)}\n')
        for a in p0:
            f.write(f'zr {a:#x} {sym(a)}\n')
    print('wrote', out, 'sends', len(sent) - b1, len(sent) - b0)
