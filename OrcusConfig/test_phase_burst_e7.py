import struct
import unittest

import phase_burst_e7 as e7


def payload(events, nonce=1, n=None, schema=7, magic=e7.MAGIC):
    data = bytearray(58)
    data[:8] = bytes((0, 51)) + struct.pack('<IH', nonce, magic)
    data[8:10] = struct.pack('<H', schema)
    assert len(events) <= e7.MAX_EVENTS
    for i, (elapsed, level, spi) in enumerate(events):
        off = e7.DATA_EVENT_BASE + i * 3
        raw = elapsed | (level << 15)
        data[off:off + 3] = struct.pack('<HB', raw, spi)
    data[e7.DATA_COUNT_OFFSET] = len(events) if n is None else n
    return bytes(data)


class E7PayloadTests(unittest.TestCase):
    def test_time_complete_events(self):
        r = e7.parse_payload(payload([(10, 1, 5), (40, 0, 6)]), 1)
        self.assertTrue(r['valid'])
        self.assertTrue(r['time_complete'])
        self.assertFalse(r['event_overflow'])
        self.assertEqual(r['event_count'], 2)
        self.assertEqual(r['events'], [
            dict(elapsed_ticks=10, level=1, spi_low=5),
            dict(elapsed_ticks=40, level=0, spi_low=6),
        ])
        self.assertFalse(r['frame_clock_verified'])

    def test_empty_window_is_not_an_idle_proof(self):
        r = e7.parse_payload(payload([]), 1)
        self.assertTrue(r['time_complete'])
        self.assertEqual(r['events'], [])
        self.assertFalse(r['frame_clock_verified'])

    def test_fourteen_events_mean_bound_hit(self):
        ev = [(5 * i, i & 1, i) for i in range(1, 15)]
        r = e7.parse_payload(payload(ev), 1)
        self.assertTrue(r['event_overflow'])
        self.assertFalse(r['time_complete'])
        self.assertEqual((r['event_count'], r['events'][-1]['elapsed_ticks']),
                         (e7.MAX_EVENTS, 70))

    def test_spi_counter_is_raw_low_byte_not_frame_id(self):
        r = e7.parse_payload(payload([(10, 0, 255), (30, 1, 0)]), 1)
        self.assertEqual([x['spi_low'] for x in r['events']], [255, 0])

    def test_invalid_envelopes_and_counts(self):
        good = payload([(10, 1, 0)])
        for bad in (good[:-1], good + b'0', payload([], magic=0xDC),
                    payload([], schema=6), payload([], nonce=0)):
            with self.assertRaises(ValueError):
                e7.parse_payload(bad, 1)
        with self.assertRaises(ValueError):
            e7.parse_payload(good, 2)
        for n in (15, 16, 255):
            with self.assertRaises(ValueError):
                e7.parse_payload(payload([(10, 1, 0)], n=n), 1)

    def test_invalid_events(self):
        bad = (
            [(0, 1, 0)],                         # elapsed must be > 0
            [(1000, 1, 0)],                      # outside the bounded capture
            [(20, 1, 0), (20, 0, 1)],             # not strictly increasing
            [(30, 1, 0), (20, 0, 1)],
            [(10, 1, 0), (20, 1, 1)],             # not an actual transition
        )
        for events in bad:
            with self.assertRaises(ValueError):
                e7.parse_payload(payload(events), 1)

    def test_previous_error_payload_is_not_accepted_as_new_success(self):
        with self.assertRaises(ValueError):
            e7.parse_payload(bytes((0, 51)) + struct.pack('<IHH', 1, e7.MAGIC, 6), 1)
            raise AssertionError('six-byte schema must not pass')


if __name__ == '__main__':
    unittest.main()
