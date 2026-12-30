import unittest
from phase_trace import analyze


def trace(spi, motion, sof=(), rx=()):
    points = [(time,event) for event,times in
              [('spi',spi),('motion',motion),('sof',sof),('rx',rx)] for time in times]
    return analyze([dict(time_us=t,event=k) for t,k in sorted(points)],125)


class TestPhase(unittest.TestCase):
    def test_wrap(self):
        x = trace([0,125,250],[1,249])['motion_before_spi']
        self.assertAlmostEqual(x['absolute_circular_deviation']['max_us'],1)
        self.assertGreater(x['concentration'],.99)

    def test_unknown_and_missing(self):
        x = trace([0,125,250,500,625],[1,2,260,600])['motion_before_spi']
        self.assertEqual((x['empty'],x['multiple'],x['rejected_intervals']),(1,1,1))
        self.assertEqual(x['single']['n'],1)
        self.assertNotIn('motion_before_spi',trace([0,125,250],[]))

    def test_independent_clocks(self):
        # Same SPI, RX and SOF edges are consistent with different sensor phases.
        spi = [125*i for i in range(33)]
        sof = [t+48 for t in spi]
        rx = [t+32 for t in spi]
        fixed = trace(spi,[t-10 for t in spi[1:]],sof,rx)
        drift = trace(spi,[t-(i+.5)*125/32 for i,t in enumerate(spi[1:])],sof,rx)
        self.assertEqual(fixed['rx_before_sof'],drift['rx_before_sof'])
        self.assertEqual(fixed['spi_before_sof'],drift['spi_before_sof'])
        self.assertEqual(fixed['motion_before_spi']['concentration'],1)
        self.assertEqual(drift['motion_before_spi']['concentration'],0)
        self.assertNotIn('phase_us',drift['motion_before_spi'])

    def test_bad_input(self):
        for t in (0,-1,float('nan')):
            with self.assertRaises(ValueError):
                analyze([],t)
        with self.assertRaises(ValueError):
            trace([0,125],[1,1])


if __name__ == '__main__':
    unittest.main()
