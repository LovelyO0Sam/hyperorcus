"""Offline checks for probe253.py. No HID access."""
import struct
import unittest
import probe253 as p


def wired_frame(nonce, words, status=0xa1, with_id=True, page=8):
    q = bytearray(65)
    off = 0 if with_id else 1
    q[off] = status
    if status != 0xa3:
        q[off + 3] = 58
    q[off + 5] = 0x96
    q[off + 7] = 0x7a
    q[off + 8:off + 12] = struct.pack('<I', nonce)
    magic = 0x7f50 + page
    q[off + 12] = magic & 255
    q[off + 13] = magic >> 8
    q[off + 14:off + 16] = struct.pack('<H', 0x0241)
    q[off + 16:off + 16 + 48] = struct.pack('<12I', *words)
    return bytes(q)


def relay_frame(nonce, words, status=2):
    q = bytearray(65)
    q[1] = status
    q[3] = 2
    if status != 163:
        q[4] = 58
    q[6] = 0x96
    q[8] = 0x7a
    q[9:13] = struct.pack('<I', nonce)
    magic = 0x7f50 + 8
    q[13] = magic & 255
    q[14] = magic >> 8
    q[15:17] = struct.pack('<H', 0x0241)
    q[17:65] = struct.pack('<12I', *words)
    return bytes(q)


WORDS = [0x02DA1A00, 3, 120000, 30000, 444, 21, 110000, 555, 91 | 89 << 8,
         5 | 1 << 8 | 27 << 24, 119000, 0x03A4]


class DecodeWired(unittest.TestCase):
    def test_with_report_id(self):
        nonce = 0x12345679 | 1
        w = p.decode(wired_frame(nonce, WORDS), nonce, False)
        self.assertEqual(w, tuple(WORDS))

    def test_without_report_id(self):
        nonce = 0x0bad0dad | 1
        w = p.decode(wired_frame(nonce, WORDS, with_id=False), nonce, False)
        self.assertEqual(w, tuple(WORDS))

    def test_wrong_nonce_and_magic_ignored(self):
        nonce = 0x5a5a5a5b
        self.assertIsNone(p.decode(wired_frame(nonce, WORDS), nonce ^ 2, False))
        f = bytearray(wired_frame(nonce, WORDS))
        f[13] ^= 0xff
        self.assertIsNone(p.decode(bytes(f), nonce, False))

    def test_reject_raises(self):
        nonce = 0x7b7b7b7b
        with self.assertRaises(RuntimeError):
            p.decode(wired_frame(nonce, WORDS, status=0xa3), nonce, False)

    def test_wrong_schema_raises(self):
        nonce = 0x1c1c1c1d
        f = bytearray(wired_frame(nonce, WORDS))
        f[14:16] = struct.pack('<H', 0x0235)
        with self.assertRaises(RuntimeError):
            p.decode(bytes(f), nonce, False)

    def test_foreign_reply_ignored(self):
        nonce = 0x2d2d2d2f
        f = bytearray(wired_frame(nonce, WORDS))
        f[3] = 7  # not a 58-byte GET payload (len sits at s+3)
        f[4] = 7
        self.assertIsNone(p.decode(bytes(f), nonce, False))


class DecodeRelay(unittest.TestCase):
    def test_ok(self):
        nonce = 0x61616161
        w = p.decode(relay_frame(nonce, WORDS), nonce, True)
        self.assertEqual(w, tuple(WORDS))

    def test_wrong_target_ignored(self):
        nonce = 0x62626262
        f = bytearray(relay_frame(nonce, WORDS))
        f[3] = 1
        self.assertIsNone(p.decode(bytes(f), nonce, True))

    def test_reject_raises(self):
        nonce = 0x63636363
        with self.assertRaises(RuntimeError):
            p.decode(relay_frame(nonce, WORDS, status=163), nonce, True)

    def test_unknown_schema_raises(self):
        nonce = 0x64646464
        f = bytearray(relay_frame(nonce, WORDS))
        f[15:17] = struct.pack('<H', 0x0240)
        with self.assertRaises(RuntimeError):
            p.decode(bytes(f), nonce, True)


class ParseWindow(unittest.TestCase):
    def test_adaptive_flags(self):
        c = p.parse8(WORDS)
        self.assertTrue(c['adaptive'])
        self.assertEqual(c['phase'], 26)
        self.assertEqual(c['period'], 90)
        self.assertEqual(c['gain'], 2)
        self.assertEqual(c['run'], 40)
        self.assertEqual(c['mode'], 3)
        self.assertEqual(c['status'], 0)
        self.assertEqual(c['scheduled'], 91)
        self.assertEqual(c['center'], 89)
        self.assertEqual(c['end_us'], 27)
        self.assertEqual(c['legacy'], 0x03a4)

    def test_not_adaptive(self):
        w = list(WORDS)
        w[0] = 0x02141400
        c = p.parse8(w)
        self.assertFalse(c['adaptive'])
        self.assertEqual(c['phase'], 20)
        self.assertEqual(c['period'], 20)

    def test_delta_wrap_is_reset(self):
        self.assertEqual(p.delta({'late': 10}, {'late': 0xffffffff + 15}, 'late'), (0, True))
        self.assertEqual(p.delta({'late': 25}, {'late': 15}, 'late'), (10, False))

    def test_window_math(self):
        prev = dict(reads=1000, early=10, late=20, decoded=990, accepted=250)
        now = dict(reads=2000, early=210, late=330, decoded=1990, accepted=500,
                   end_us=21, scheduled=91, center=90)
        r = p.window(prev, now)
        self.assertEqual(r['reads'], 1000)
        self.assertEqual(r['votes'], 510)
        self.assertEqual(r['unjudged'], 490)
        self.assertAlmostEqual(r['coverage'], 0.51)

    def test_summarize_states(self):
        base = dict(reads=100, votes=99, unjudged=1, early=40, late=59,
                    decoded=100, accepted=25, reads_reset=False, early_reset=False,
                    late_reset=False, end_us=20, scheduled=91, center=90)
        row = dict(base, t=1.0)
        s = p.summarize([row], True, 3)
        self.assertEqual(s['rows'], 1)
        self.assertEqual(s['reads'], 100)
        self.assertAlmostEqual(s['coverage'], 0.99)
        self.assertIn('coverage', s['note'])
        self.assertIn('adaptive frame sync is OFF', p.summarize([row], False, 3)['note'])
        self.assertIn('not armed', p.summarize([row], True, 0)['note'])
        empty = dict(base, reads=0, votes=0, coverage=None)
        self.assertIn('no reads', p.summarize([empty], True, 3)['note'])
        novote = dict(base, votes=0, coverage=0.0)
        self.assertIn('zero valid votes', p.summarize([novote], True, 3)['note'])
        self.assertEqual(p.summarize([row], True, 3)['counter_resets'], 0)


if __name__ == '__main__':
    unittest.main()
