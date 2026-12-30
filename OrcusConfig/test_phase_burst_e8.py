import unittest
from test_phase_burst_e7 import payload
import phase_burst_e8 as e8


def decode(events):
    return e8.parse_payload(payload(events, schema=8, magic=e8.MAGIC), 1)


class JointCapture(unittest.TestCase):
    def test_wrap_and_wait(self):
        obs = decode([(0,1,255),(20,0,255),(39,0,0),(41,1,0)])
        self.assertEqual(obs['fall_to_counter_ticks'], [19])
        self.assertEqual(obs['missed_increments'], 0)
        self.assertFalse(obs['frame_clock_verified'])

    def test_ambiguity(self):
        for end in [(15,1,1),(15,0,2),(15,1,0)]:
            obs = decode([(1,1,0),(6,0,0),end])
            self.assertEqual(obs['fall_to_counter_ticks'], [])

    def test_initial_low_and_truncation(self):
        obs = decode([(i,0,i) for i in range(14)])
        self.assertTrue(obs['event_overflow'])
        self.assertFalse(obs['time_complete'])
        self.assertEqual(obs['fall_to_counter_ticks'], [])

    def test_malformed(self):
        for events in [[], [(500,0,1)], [(1,1,1),(2,1,1)], [(2,1,1),(2,0,1)]]:
            with self.assertRaises(ValueError):
                decode(events)
        with self.assertRaises(ValueError):
            e8.parse_payload(payload([(1,1,1)]), 1)
