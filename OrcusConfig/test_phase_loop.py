"""Offline regressions: no device I/O or firmware writes."""
import math
import unittest

from phase_loop import simulate, summary


class PhaseLoopTests(unittest.TestCase):
    def test_early_read_uses_latest_ready_sensor_frame(self):
        counts, latencies = simulate(8000, 20000, cycles=4, read_lead_us=110)
        self.assertEqual(latencies, [175.0, 150.0, 175.0, 150.0])
        self.assertEqual(counts, [3, 2, 3])
        self.assertEqual(summary(8000, 20000, read_lead_us=110)['latency_mean'], 162.5)

    def test_arbitrary_frame_grid_and_actual_read_deadline(self):
        rate, sensor = 4000, 12345
        drift, lead = 3000, 100
        counts, latency = simulate(rate, sensor, drift, cycles=30, read_lead_us=lead)
        frame = 1e6 / sensor * (1 + drift / 1e6)
        captures = []
        for i in range(1, 31):
            boundary = i * 250.0
            captures.append(boundary - latency[i - 1])
            self.assertAlmostEqual(captures[-1] / frame, round(captures[-1] / frame), places=7)
            self.assertLessEqual(captures[-1] + 28, boundary - lead + 1e-7)
            self.assertGreater(captures[-1] + frame + 28, boundary - lead - 1e-7)
        self.assertEqual(counts, [round((b-a)/frame) for a, b in zip(captures, captures[1:])])

    def test_late_spi_read_misses_delivery_deadline_not_capture_grid(self):
        # Wired SPI+commit = 9us. Starting at -8us cannot deliver this read
        # before the boundary, so the preceding completed read is used.
        self.assertEqual(simulate(8000, 20000, cycles=4, read_lead_us=8),
                         ([2,3,2], [175.0,200.0,175.0,200.0]))
        # Wireless adds 43us after the read; 51us still misses the deadline.
        _, latency = simulate(8000, 20000, wireless=True, cycles=4, read_lead_us=51)
        self.assertTrue(all(x >= 125 + 51 + 28 for x in latency), latency)


if __name__ == '__main__':
    unittest.main()
