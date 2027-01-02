"""Offline only: check whether the stock USB pipeline emits a report for a
zero-delta motion beat (needed before building the W241 empty-beat fill).

Mirrors test240.real_pipeline: warm up with its original four beats, then feed
probe beats and watch the USB send stub (0xe08583c).

Run in a fresh Python process with the project dependencies:
    cd OrcusConfig/research/W240-LAB
    python -B probe_zerofill.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import test240 as t
import build240 as B
from test210 import Arm, S, HW, SPIM, call, setpkt, drain, rx
import phase_motion_queue_candidate as q

b, im = B.build()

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
    print('warmup beats (real_pipeline shape):')
    for f in range(4):
        m.uc.mem_write(rx, bytes([0, 0xa0 if f == 0 else 0x80, 0xb7, (f + 1) & 255, 0, (f * 2) & 255, 0])); irq(7)
        if m.byte(HW + 1): irq()
        m.run(q.THREAD, count=2000000)
        print(f'  f={f}: sent={len(sent)} dispatched={m.u32(HW + 0x6c)}')
    assert len(sent) == 4 and m.u32(HW + 0x6c) == 4, (len(sent), sent)

    probes = {
        'all-zero payload, status 0xa0, gate 0xb7': [0, 0xa0, 0xb7, 0, 0, 0, 0],
        'all-zero payload, status 0x80, gate 0xb7': [0, 0x80, 0xb7, 0, 0, 0, 0],
        'repeat frame gate 0xb6, dx=6 (currently suppressed)': [0, 0x80, 0xb6, 0, 0, 6, 0],
    }
    for name, payload in probes.items():
        base_s, base_d = len(sent), m.u32(HW + 0x6c)
        m.uc.mem_write(rx, bytes(payload)); irq(7)
        if m.byte(HW + 1): irq()
        m.run(q.THREAD, count=2000000)
        print(f'{name}: dispatched {base_d}->{m.u32(HW + 0x6c)} sent {base_s}->{len(sent)}')
