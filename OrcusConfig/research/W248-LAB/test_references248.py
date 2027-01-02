"""Replay identical reference faults on both compiled images without HID."""
from test_gate248 import *


def replay(version):
    b, im = B.firmware87.build(extended=version)
    rows = {}
    for step, base in ((cycle, 218), (gate_cycle, 90)):
        for fault in ('old_sof', 'transition', 'wired', 'bad_stamp', 'expired_ack', 'cadence'):
            rf = int(fault != 'old_sof')
            with Arm(im, layout=S.LAYOUT) as m:
                start(m, rf, 20, base)

                def read(t, stamp=169):
                    m.put32(e1.GRTC, t & 0xffffffff)
                    m.put32(TIMER+0x554, stamp)
                    return step(m, b, 164)[2]

                def produce(t, seq):
                    m.put32(e1.GRTC, t & 0xffffffff)
                    m.run(b.symbols['ref208'], rf, seq, 0)

                t = 0xfffffff0
                produce(t-125*(4 if rf else 1), 4)
                produce(t, 8)
                if not rf:
                    cc = read(t+152)
                    assert m.u32(HW+96) == int(version == 247)
                else:
                    assert read(t+27) == 1991 and m.byte(HW+84) == 3
                    if fault in ('transition','wired'):
                        m.uc.mem_write(e1.TRANSPORT, bytes([4 if fault=='transition' else 0]))
                    elif fault == 'expired_ack':
                        produce(t+500,12)
                    elif fault == 'cadence':
                        produce(t+125,12)
                    cc = read(t+(750 if fault=='expired_ack' else 152),
                              1616 if fault=='bad_stamp' else 169)
                    assert m.u32(HW+96) == 1
                if version == 248:
                    assert cc == 1997 and not m.byte(HW+84), fault
                rows[step.__name__+'/'+fault] = cc
                stop(m)
    return rows


def boundaries():
    b, im = B.build()
    for rf, limit in ((0,130),(1,249)):
        with Arm(im, layout=S.LAYOUT) as m:
            start(m,rf,20,218)
            def sample(t):
                m.put32(e1.GRTC,t)
                m.put32(TIMER+0x554,169)
                return cycle(m,b,164)[2]
            for age in (0,limit,limit+1,-1,-63,-64):
                m.put32(HW+20,10000)
                m.put32(HW+24,10000)
                m.uc.mem_write(HW+37,bytes([rf+1]*2))
                n=m.u32(HW+96)
                sample(10000+age)
                assert m.u32(HW+96)-n == int(0<=age<=limit)
                assert m.byte(HW+38)==(rf+1 if -63<=age<0 else 0)
                if -63<=age<0:
                    sample(10125+age)
                    assert m.u32(HW+96)==n+1 and not m.byte(HW+38)
            stop(m)


if __name__ == '__main__':
    before, after = replay(247), replay(248)
    assert all(v==1991 for v in before.values()), before
    boundaries()
    print('PASS',len(after),'fault replays and both age/defer boundaries')
    (B.LAB/'references248.json').write_text(json.dumps(dict(W247=before,W248=after),indent=2))
