import struct,unittest
from phase_motion_publish import coherent_read,unpack_payload,MASK_HI

class PublishTests(unittest.TestCase):
    def valid(self,a,b,**kw):
        opts=dict(epoch='e',clock_id='c',current_epoch='e',maximum_intervening_publications=0)
        opts.update(kw)
        return coherent_read(a,struct.pack('<III',0xffffffff,MASK_HI|(1<<20),2),b,**opts)
    def test_even_and_rollover(self):
        v=self.valid(2,2);self.assertEqual(v.after,2);self.assertEqual(v.level,1)
    def test_busy_changed_zero_stale_or_unknown_bound_rejected(self):
        for a,b in ((1,1),(2,4),(0,0)):
            self.assertIsNone(self.valid(a,b))
        self.assertIsNone(self.valid(4,4,last_seq=4))
        self.assertIsNone(self.valid(4,4,maximum_intervening_publications=None))
        self.assertIsNone(self.valid(4,4,maximum_intervening_publications=32768))
        self.assertIsNone(self.valid(4,4,current_epoch='old'))
    def test_width_invalid(self):
        with self.assertRaises(ValueError):unpack_payload(struct.pack('<III',1,0,10),'e','c')
