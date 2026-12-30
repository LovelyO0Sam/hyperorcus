import unittest
from dataclasses import replace
from phase_frame_shadow import Sample, ShadowLoop, synthetic


class FrameShadow(unittest.TestCase):
    def test_drift(self):
        for wireless in (False, True):
            for ppm in (-500,0,500):
                r = synthetic(wireless,ppm)
                self.assertGreater(r['tracked'],7900)
                self.assertEqual(r['state'],'tracking')
                self.assertLessEqual(r['max_error_after_128_us'],1.25)

    def test_misses_latch(self):
        first = Sample(0,0,38,66,70,75,121,125,78,116)
        second = Sample(1,1,163,191,195,200,246,250,203,241)
        for changes in [dict(frame=0),dict(frame=2),dict(slot=2),dict(tx=None),
                        dict(rx=247),dict(tx=201),dict(armed=249),dict(ready=194),
                        dict(poll=375),dict(spi=float('nan')),dict(capture=160,ready=188,spi=192)]:
            with self.subTest(changes=changes):
                loop = ShadowLoop(True)
                self.assertEqual(loop.observe(first),0)
                self.assertIsNone(loop.observe(replace(second,**changes)))
                self.assertIsNone(loop.observe(second))
                self.assertEqual(loop.state,'fault')

    def test_sign_and_mode(self):
        s = Sample(0,0,80,108,112,117,121,125)
        self.assertIsNone(ShadowLoop(True).observe(s))
        self.assertGreater(ShadowLoop(False).observe(replace(s,ready=105)),0)
        self.assertLess(ShadowLoop(False).observe(replace(s,ready=110)),0)
