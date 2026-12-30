import unittest
from dataclasses import replace,fields
from phase_edge_capture import TIME_MASK
from phase_single_capture_window import Preconditions,validate_window
READY=Preconditions(**{f.name:True for f in fields(Preconditions)})

class OneShotModel(unittest.TestCase):
    def test_any_gate_missing(self):
        for f in fields(READY):
            self.assertEqual(validate_window(100,110,111,105,True,
                evidence=replace(READY,**{f.name:False}))["status"],"not_permitted")
    def test_latest_only(self):
        d=validate_window(100,110,111,105,True,evidence=READY)
        self.assertEqual(d["status"],"one_latest_capture_in_window")
        self.assertEqual(d["capture_after_start_ticks"],5)
        self.assertFalse(d["event_count_known"])
        self.assertFalse(d["frame_clock_verified"])
    def test_no_edge_not_a_frame_count(self):
        d=validate_window(100,110,111,0,False,evidence=READY)
        self.assertEqual(d["status"],"no_latched_event_in_short_window")
        self.assertFalse(d["event_count_known"])
    def test_timing_and_drain_limits(self):
        for start,end,drained in ((100,165,166),(100,110,119),(100,99,101)):
            self.assertEqual(validate_window(start,end,drained,105,True,evidence=READY)["status"],
                             "timing_overrun")
    def test_stale_same_tick_future(self):
        for cc in (99,100,112):
            self.assertEqual(validate_window(100,110,111,cc,True,evidence=READY)["status"],
                             "stale_or_outside_window")
    def test_rollover(self):
        d=validate_window(TIME_MASK-5,3,4,1,True,evidence=READY)
        self.assertEqual(d["status"],"one_latest_capture_in_window")
        self.assertEqual(d["capture_after_start_ticks"],7)

if __name__=="__main__":unittest.main()