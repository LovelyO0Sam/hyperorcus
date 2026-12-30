import struct,unittest
from phase_motion_compact import decode_compact,MASK_HI
class CompactRecordTests(unittest.TestCase):
    def test_decode_rollover(self):
        self.assertEqual(decode_compact(struct.pack('<IIIB',0xffffffff,7,1,0),'e','c').after,(8<<32)|1)
        self.assertEqual(decode_compact(struct.pack('<IIIB',0xffffffff,MASK_HI,1,1),'e','c').after,1)
    def test_normal_high_and_invalid_format(self):
        d=decode_compact(struct.pack('<IIIB',7,4,8,1),'e','c')
        self.assertEqual(d.after,(4<<32)|8)
        with self.assertRaises(ValueError):decode_compact(bytes(12),'e','c')
        with self.assertRaises(ValueError):decode_compact(struct.pack('<IIIB',7,0x100000,8,1),'e','c')
