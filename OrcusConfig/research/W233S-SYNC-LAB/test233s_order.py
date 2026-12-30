"""Offline order check: W233S writes the public sync table after cfg_apply."""
import sys
from pathlib import Path
LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))
sys.path.insert(0, str(LAB.parent / 'W63-V3-DPLL-LAB'))
from test210 import Arm, S, init_hw
import firmware87


def order(sync_after):
    b, im = firmware87.build(extended=233, sync_after=sync_after)
    events = []
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m)
        m.put32(0x2300df78, 0)
        m.put32(0x2300bb80, 1); m.put32(0x2300bb84, 1)
        m.uc.mem_write(0x2300e1ec, b'\x00')
        def wr(c):
            events.append(('wr', c.reg('r0'), c.reg('r1')))
            return 1
        m.stub(0x0E06DAE0, effect=wr)
        cfg = b.symbols['cfg_sensor_apply']
        m.stub(cfg, effect=lambda c: events.append(('cfg',)) or 1)
        r = m.run(b.symbols['hw_sync_enter'])
        assert r == 1, (hex(r), events[:5])
    return events


def main():
    base = order(False)
    fixed = order(True)
    assert base and fixed
    print('W233 default first events:', base[:4])
    print('W233S fixed first events:', fixed[:4])
    assert base[0][0] == 'wr', base[:4]
    assert fixed[0][0] == 'cfg', fixed[:4]
    for ev in (base, fixed):
        writes = [e for e in ev if e[0] == 'wr']
        assert any(r == 0x48 and v == 0xfc for _, r, v in writes)
        assert any(r == 0x42 and v == 0x19 for _, r, v in writes)
    assert next(i for i, e in enumerate(fixed) if e[0] == 'cfg') < next(i for i, e in enumerate(fixed) if e[0] == 'wr')
    assert next(i for i, e in enumerate(base) if e[0] == 'wr') < next(i for i, e in enumerate(base) if e[0] == 'cfg')
    print('PASS: cfg_apply before sync table in W233S; table complete')


if __name__ == '__main__':
    main()
