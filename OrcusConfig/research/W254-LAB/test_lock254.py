"""W254 holdover, recapture, weighting and diagnostic boundary tests."""
import unittest
from fixture254 import Arm, B, HW, S, cycle, start, stop
from probe254 import probe, SCHEMA
from test_probe253 import wired_frame, relay_frame, WORDS


class Acquisition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.builder, cls.image = B.build()

    def step(self, m, pair):
        return cycle(m, self.builder, markers=pair, worker=True)[:2]

    def charge(self, m, radio, sign):
        start(m, radio, base=219, gain=2, run=24, worker=True)
        # The ISR processes the completed pair on the following burst.
        self.step(m, (190,190))
        for i in range(10):
            self.step(m, (190+i,191+i) if sign>0 else (191+i,191+i))
        self.assertEqual(self.step(m,(200,200)), (91+4*sign,91+sign))
        self.assertEqual(m.u32(HW+76)+m.u32(HW+116), 10)

    def test_hold_and_timeout(self):
        for radio in (0,1):
            for sign in (-1,1):
                with Arm(self.image, layout=S.LAYOUT) as m:
                    self.charge(m,radio,sign)
                    for i in range(1,13):
                        u,c=self.step(m,(200,200))
                        self.assertEqual(u, (91+4*sign if i<=2 else 91+sign if i<12 else 91))
                        self.assertEqual(c,91+sign if i<12 else 91)
                        self.assertEqual(m.byte(HW+122), i%12)
                        self.assertEqual(m.u32(HW+76)+m.u32(HW+116), 10)
                    self.assertEqual(m.u32(HW+64),0)
                    stop(m)

    def test_return_weight(self):
        for radio in (0,1):
            for sign in (-1,1):
                with Arm(self.image, layout=S.LAYOUT) as m:
                    self.charge(m,radio,sign)
                    for i in range(7):
                        self.step(m, (201+i,201+i) if sign>0 else (200+i,201+i))
                    self.assertEqual(m.byte(HW+81),91+sign)
                    self.assertEqual(int.from_bytes(m.uc.mem_read(HW+64,2),'little',signed=True),-23*sign)
                    # 4 residual points - 3 singles - 3 x 8. Next vote crosses 24.
                    self.assertEqual(self.step(m,(207,207)),(91-3*sign,91))
                    stop(m)

    def test_reject_false_hold(self):
        for radio in (0,1):
            for pair in ((0,0),(255,255),(201,202),(201,200)):
                with Arm(self.image, layout=S.LAYOUT) as m:
                    self.charge(m,radio,1)
                    self.step(m,pair)
                    self.assertEqual(self.step(m,(200,200)),(92,92))
                    self.assertEqual(m.u32(HW+76)+m.u32(HW+116),10)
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
