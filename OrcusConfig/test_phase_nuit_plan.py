import unittest
from phase_nuit_plan import Plan, latest, decode
from phase_nuit_audit import recipes


def solve(**kw):
    return latest(**(dict(wireless=True,publish=11,guard=2,switch=5,rearm=15)|kw))


class FrameTests(unittest.TestCase):
    def test_reference(self):
        w=Plan(44,56,True)
        self.assertEqual((w.pair,w.read,w.check),((119,50),101,116))
        self.assertEqual(125-w.check-11,-2)
        a=solve()
        self.assertEqual((a.pair,a.read,a.check),((115,46),97,112))
        self.assertEqual(a.timer_ticks,(32,96,156,912,932,992,1152))
        self.assertEqual(solve(shift=3).read,94)

    def test_wired(self):
        a=Plan(44,46,False)
        self.assertEqual((a.pair,a.read,a.check),((44,90),91,106))
        self.assertEqual(solve(wireless=False,publish=17,rearm=18),a)

    def test_deadlines(self):
        self.assertIsNone(solve(switch=45.25))
        self.assertIsNone(solve(rearm=50))
        self.assertIsNone(solve(shift=125))
        with self.assertRaises(ValueError):
            solve(publish=-1)

    def test_budgets(self):
        for wireless in (False,True):
            for us in range(126):
                a=solve(wireless=wireless,publish=us)
                if a:
                    self.assertEqual(a.check+us+2,125)
                else:
                    self.assertGreater((56 if wireless else 46)+16+us+2,125)

    def test_capture(self):
        raw=bytes.fromhex("00 84 bf 00 80 ff 7f 5f 12")
        self.assertEqual(decode(raw),dict(motion=132,x=-32768,y=32767,quality=95,raw_sum=18))
        for bad in (raw[:-2],raw+b"X",bytes(9)):
            with self.assertRaises(ValueError):
                decode(bad)

    def test_stock(self):
        self.assertEqual(recipes(),dict(A=["4.1"],B=["4.2"],sync=[]))
