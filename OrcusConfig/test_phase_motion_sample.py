import unittest
import struct
from phase_motion_sample import MOD,LevelBracket,PassiveObserver,decode_record

def sample(a,b,level,epoch='one',clk='local'):
    return LevelBracket(epoch,clk,a%MOD,b%MOD,level)

class PassiveObserverTests(unittest.TestCase):
    def test_default_off_no_data(self):
        o=PassiveObserver()
        self.assertEqual(o.observe(sample(1,2,1)),{'state':'disabled'})
        self.assertIsNone(o.previous)
    def test_opposite_brackets_not_edge_count(self):
        o=PassiveObserver();o.activate(True)
        self.assertEqual(o.observe(sample(10,11,1))['state'],'baseline')
        r=o.observe(sample(20,22,0))
        self.assertEqual(r['state'],'at_least_one_transition')
        self.assertEqual(r['interval_ticks'],12)
        self.assertIsNone(r['exact_edge_tick']);self.assertIsNone(r['transition_count']);self.assertFalse(r['frame_clock_verified'])
        self.assertTrue(o.observe(sample(23,24,0))['unobserved_transitions_possible'])
    def test_fail_closed_on_flags_gaps_and_clock_change(self):
        o=PassiveObserver(max_bracket_ticks=8,max_gap_ticks=100);o.activate(True)
        o.observe(sample(100,101,1))
        self.assertEqual(o.observe(sample(110,119,0))['state'],'invalid')
        self.assertEqual(o.observe(sample(120,121,1))['state'],'baseline')
        self.assertEqual(o.observe(sample(122,123,0,clk='other'))['state'],'new_baseline')
        self.assertEqual(o.observe(sample(224,225,1,clk='other'))['state'],'new_baseline')
    def test_wrap_and_backward(self):
        o=PassiveObserver();o.activate(True)
        self.assertEqual(o.observe(sample(MOD-3,MOD-2,1))['state'],'baseline')
        g=o.observe(sample(0,2,0))
        self.assertEqual(g['interval_ticks'],5)
        self.assertEqual(o.observe(sample(MOD-10,MOD-9,1))['state'],'new_baseline')
    def test_record_unpack_no_hidden_conversion(self):
        self.assertEqual(decode_record(struct.pack('<IIIIB',1,2,3,4,1),'e','c'),
                         LevelBracket('e','c',1|(2<<32),3|(4<<32),1))
        with self.assertRaises(ValueError):decode_record(bytes(16),'e','c')
        with self.assertRaises(ValueError):decode_record(struct.pack('<IIIIB',1,0x100000,3,4,1),'e','c')
