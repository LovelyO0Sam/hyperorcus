import unittest
from dataclasses import fields, replace
from phase_edge_capture import Evidence, EdgeObserver, Snapshot, TIME_MASK, COUNT_MASK

READY=Evidence(**{f.name:True for f in fields(Evidence)})

def snap(t,c,edge=None,epoch=1,**kw):
    return replace(Snapshot(epoch,t,(t+1)&TIME_MASK,c,c,edge,edge,True),**kw)

class EdgeCapture(unittest.TestCase):
    def test_default_off_and_all_gates(self):
        for f in fields(READY):
            obs=EdgeObserver()
            self.assertEqual(obs.observe(snap(10,0),replace(READY,**{f.name:False})).status,
                             "disabled_or_unverified")
        self.assertEqual(EdgeObserver().observe(snap(10,0)).status,"disabled_or_unverified")

    def test_count_with_only_latest_time(self):
        obs=EdgeObserver()
        self.assertEqual(obs.observe(snap(10,0),READY).status,"baseline")
        r=obs.observe(snap(20,3,19),READY)
        self.assertEqual((r.count,r.last_edge,r.irretrievable_timestamps),(3,19,2))
        self.assertFalse(r.frame_clock_verified)
        self.assertEqual(obs.observe(snap(30,3,19),READY).count,0)

    def test_modular_wrap(self):
        obs=EdgeObserver()
        obs.observe(snap(TIME_MASK-4,COUNT_MASK,TIME_MASK-5),READY)
        r=obs.observe(snap(3,1,2),READY)
        self.assertEqual((r.status,r.count,r.last_edge),("observed_edges",2,2))

    def test_torn_snapshot_and_reacquire(self):
        for kw in ({"count1":3},{"last1":19},{"last0":18,"last1":19}):
            o=EdgeObserver()
            o.observe(snap(10,0),READY)
            self.assertEqual(o.observe(snap(20,2,18,**kw),READY).status,"torn_snapshot")
            self.assertEqual(o.observe(snap(30,3,29),READY).status,"baseline")

    def test_width_invalid_hardware_and_bad_fields(self):
        for bad in (snap(10,1,9,end=50),snap(10,1,9,hardware_valid=False),
                    snap(10,1,9,count0=-1),snap(10,1,9,last1=TIME_MASK+1)):
            self.assertNotEqual(EdgeObserver().observe(bad,READY).status,"baseline")

    def test_epoch_gaps_and_backwards(self):
        o=EdgeObserver(max_gap_ticks=100)
        o.observe(snap(20,3,10),READY)
        self.assertEqual(o.observe(snap(19,4,18),READY).status,"gap_or_clock_backwards")
        self.assertEqual(o.observe(snap(30,5,25),READY).status,"baseline")
        self.assertEqual(o.observe(snap(200,6,199),READY).status,"gap_or_clock_backwards")
        self.assertEqual(o.observe(snap(201,6,199),READY).status,"baseline")
        self.assertEqual(o.observe(snap(202,0,epoch=2),READY).status,"baseline")

    def test_changed_timestamp_without_count_and_old_edge(self):
        o=EdgeObserver();o.observe(snap(20,1,18),READY)
        self.assertEqual(o.observe(snap(25,1,24),READY).status,"timestamp_without_count")
        o.observe(snap(30,1,24),READY)
        self.assertEqual(o.observe(snap(35,2,25),READY).status,"edge_outside_bracket")

    def test_count_bound_and_wrap_bound(self):
        o=EdgeObserver()
        o.observe(snap(10,100),READY)
        self.assertEqual(o.observe(snap(20,99,19),READY).status,"count_outside_bound")
        with self.assertRaises(ValueError):
            EdgeObserver(max_gap_ticks=1<<32)
        with self.assertRaises(ValueError):
            EdgeObserver(max_gap_ticks=1_000_000,max_edges_per_tick=5000)

    def test_enabled_drops_and_rebaseline(self):
        o=EdgeObserver();o.observe(snap(10,1,9),READY)
        self.assertEqual(o.observe(snap(20,2,19),Evidence()).status,"disabled_or_unverified")
        self.assertEqual(o.observe(snap(30,3,29),READY).status,"baseline")

if __name__ == "__main__":
    unittest.main()