"""W256 sectors, recapture, weighting and diagnostic boundary tests."""
import unittest
from fixture261 import Arm, B, HW, S, cycle, start, stop
from probe261 import probe, SCHEMA
from test_probe253 import wired_frame, relay_frame, WORDS


class Acquisition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.builder, cls.image = B.build()

    def step(self, m, pair):
        return cycle(m, self.builder, markers=pair, worker=True)[:2]

    def charge(self, m, radio, sign):
        start(m, radio, base=219, gain=2, run=24, worker=True)
        # The ISR processes the completed samples on the following burst.
        self.step(m, (190,190))
        for i in range(10):
            self.step(m, (190+i,191+i) if sign>0 else (191+i,191+i))
        self.assertEqual(self.step(m,(200,200)), (91+3*sign,91+sign))
        self.assertEqual(m.u32(HW+76)+m.u32(HW+116), 10)

    def test_hold_and_timeout(self):
        for radio in (0,1):
            for sign in (-1,1):
                with Arm(self.image, layout=S.LAYOUT) as m:
                    self.charge(m,radio,sign)
                    for i in range(1,21):
                        u,c=self.step(m,(200,200))
                        self.assertEqual(u, (91+3*sign if i==1 else 91+sign if i<7 else 89 if i<20 and sign>0 else 91))
                        self.assertEqual(c,91+sign if i<20 else 91)
                        self.assertEqual(m.byte(HW+122), i%20)
                        self.assertEqual(m.u32(HW+76)+m.u32(HW+116), 10)
                    self.assertEqual(m.u32(HW+64),0)
                    stop(m)

    def test_sectors(self):
        for rf in (0,1):
            for gain in range(5):
                for base in (80,91,105):
                    with Arm(self.image,layout=S.LAYOUT) as m:
                        start(m,rf,base=128+base,gain=gain,worker=True)
                        def clip(x):
                            return min(105,max(80,x))
                        # First 2 has no acquisition boost. 2->1 and 1->2
                        # rebase, but a normal 3->1 reversal must not.
                        for _ in range(3): self.step(m,(190,190,190))
                        self.step(m,(190,191,191))
                        self.assertEqual(self.step(m,(192,192,192)),(clip(base+gain),base))
                        c=clip(base+6) if gain else base
                        soft=max(1,gain-1) if gain else 0
                        self.assertEqual(self.step(m,(192,193,193)),(clip(c-soft),c))
                        c=clip(base-2) if gain else base
                        self.assertEqual(self.step(m,(193,193,194)),(clip(c+gain+(4 if gain else 0)),c))
                        self.assertEqual(self.step(m,(195,195,195)),(clip(c+soft),c))
                        self.assertEqual(self.step(m,(195,195,195)),(clip(c-soft),c))
                        self.assertEqual((m.u32(HW+76),m.u32(HW+116)),(3,2))
                        stop(m)

    def test_ambiguous_middle(self):
        for rf in (0,1):
            for triple in [(190,192,191),(191,190,191),(191,191,190),
                           (190,0,191),(190,255,191),(0,191,191),(190,190,255)]:
                with Arm(self.image,layout=S.LAYOUT) as m:
                    start(m,rf,worker=True)
                    for _ in range(3): self.step(m,(190,190,190))
                    self.step(m,triple)
                    self.assertEqual(self.step(m,(191,191,191)),(91,91))
                    self.assertEqual(m.u32(HW+76)+m.u32(HW+116),0)
                    self.assertEqual(m.u32(HW+64),0)
                    stop(m)


class Probe(unittest.TestCase):
    def test_wired_and_relay(self):
        for rf,make in enumerate((wired_frame, relay_frame)):
            raw=bytearray(make(17,WORDS))
            with self.assertRaises(RuntimeError):
                probe.decode(raw,17,rf,SCHEMA)
            raw[14+rf:16+rf]=SCHEMA.to_bytes(2,'little')
            self.assertEqual(probe.decode(raw,17,rf,SCHEMA),tuple(WORDS))
            self.assertIsNone(probe.decode(raw[:63],17,rf,SCHEMA))

    def test_wrap(self):
        a=list(WORDS)
        a[0]=0x02dbfc00
        a[7]=65535
        b=list(a)
        b[2]+=6
        b[7]+=4
        b[3]+=1
        b[9]=1<<24
        prev,now=map(probe.parse8,(a,b))
        self.assertTrue(prev['gate'] and prev['adaptive'])
        self.assertEqual(prev['phase'],124)
        row=probe.window(prev,now)
        self.assertTrue(row['valid'])
        self.assertEqual((row['early'],row['end_error_us']),(4,2))
        boundary=[dict(row,end_us=124,end_error_us=0),dict(row,end_us=0,end_error_us=1)]
        self.assertEqual(probe.summarize(boundary,True,3)['end_median_us'],124.5)
        self.assertEqual(probe.delta({'late':2},{'late':0xfffffffe},'late'),(4,False))
        for bad in (dict(now,phase=99),dict(now,early=0),dict(now,late=900)):
            row=probe.window(prev,bad)
            self.assertIsNone(row['coverage'])
            summary=probe.summarize([row],True,3)
            self.assertEqual(summary['invalid_windows'],1)
            self.assertIsNone(summary['coverage'])


if __name__ == '__main__':
    unittest.main()
