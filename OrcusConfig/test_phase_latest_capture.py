import unittest
from dataclasses import fields,replace
from phase_latest_capture import LatestEvidence, Capture, ObserveLatest, TIME_MASK

READY=LatestEvidence(**{f.name:True for f in fields(LatestEvidence)})
def snap(before,after,t,epoch=1,valid=True):
    return Capture(epoch,before,after,t>>32,t&0xffffffff,t>>32,valid)

class LatestCaptureTest(unittest.TestCase):
    def test_off_and_missing_evidence(self):
        r=snap(100,101,90)
        for f in fields(READY):
            self.assertEqual(ObserveLatest().observe(r,replace(READY,**{f.name:False})).status,
                             "disabled_or_unverified")
    def test_latest_value_age_not_event_count(self):
        o=ObserveLatest()
        a=o.observe(snap(100,104,90),READY)
        self.assertEqual((a.age_min,a.age_max),(10,14))
        b=o.observe(snap(110,114,112),READY)
        self.assertEqual((b.status,b.age_min,b.age_max,b.time_since_observed_capture),
                         ("new_latest_capture_value",0,2,22))
        self.assertFalse(b.event_count_known)
        self.assertFalse(b.frame_clock_verified)
        c=o.observe(snap(120,124,112),READY)
        self.assertEqual(c.status,"unchanged_capture_value")
        self.assertIsNone(c.time_since_observed_capture)
    def test_rollover(self):
        o=ObserveLatest()
        o.observe(snap(TIME_MASK-6,TIME_MASK-3,TIME_MASK-10),READY)
        r=o.observe(snap(0,3,1),READY)
        self.assertEqual((r.age_min,r.age_max,r.time_since_observed_capture),(0,2,12))
    def test_invalids_reset(self):
        o=ObserveLatest()
        o.observe(snap(10,11,9),READY)
        self.assertEqual(o.observe(replace(snap(20,21,19),high1=1),READY).status,"torn_capture")
        self.assertEqual(o.observe(snap(30,31,27),READY).status,"baseline")
        self.assertEqual(o.observe(snap(40,41,40,valid=False),READY).status,"no_valid_capture")
        self.assertEqual(o.observe(snap(50,51,49),READY).status,"baseline")
        self.assertEqual(o.observe(snap(60,90,59),READY).status,"read_window_too_wide")
    def test_bad_age_backward_epoch(self):
        o=ObserveLatest(max_gap=100,max_age=100)
        self.assertEqual(o.observe(snap(100,101,102),READY).status,"stale_or_future_capture")
        self.assertEqual(o.observe(snap(200,201,50),READY).status,"stale_or_future_capture")
        o.observe(snap(300,301,299),READY)
        self.assertEqual(o.observe(snap(310,311,298),READY).status,
                         "capture_went_backwards_or_far_outside_bracket")
        self.assertEqual(o.observe(snap(320,321,319),READY).status,"baseline")
        self.assertEqual(o.observe(snap(1,2,0,epoch=2),READY).status,"baseline")
    def test_previous_window_new_value_reject(self):
        o=ObserveLatest()
        o.observe(snap(100,101,90),READY)
        self.assertEqual(o.observe(snap(120,121,95),READY).status,
                         "capture_went_backwards_or_far_outside_bracket")

if __name__=="__main__":unittest.main()