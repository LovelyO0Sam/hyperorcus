import unittest
from reference import schedule,SofTracker,SamplePolicy

def rx(m=0x84,q=100,x=1,y=-1,ob=0xb7):return bytes([0,m,ob])+x.to_bytes(2,'little',signed=True)+y.to_bytes(2,'little',signed=True)+bytes([q,0])
ARGS=dict(tx_amount=9,rx_amount=9,ended=True,token_matches=True)
BUDGET=dict(write_overhead=0,read_pause=60,read_overhead=0,switch_cost=16,publish=176,guard=32,rearm=176)
class TestReference(unittest.TestCase):
    def test_timing_8mbps(self):
        a=schedule(**BUDGET);self.assertIsNotNone(a);self.assertEqual(a.read-a.start,752);self.assertLessEqual(a.finish+32,2000)
        self.assertIsNone(schedule(**(BUDGET|dict(read_overhead=48))))
        self.assertIsNone(schedule(**(BUDGET|dict(write_overhead=32))))
        self.assertIsNone(schedule(**(BUDGET|dict(read_pause=0))))
    def test_timing_matrix(self):
        n=0
        for w in range(0,49,4):
            for pause in range(16,97,4):
                for overhead in range(0,65,4):
                    for pub in (64,176,240,320,512):
                        a=schedule(**(BUDGET|dict(write_overhead=w,read_pause=pause,read_overhead=overhead,publish=pub)))
                        if a:
                            self.assertLessEqual(a.second+32+w,a.switch)
                            self.assertLessEqual(a.read+144+pause+overhead,a.check)
                            self.assertLessEqual(a.finish+32,2000)
                        n+=1
        self.assertEqual(n,23205)
    def test_sof_wrap_duplicate_and_expiry(self):
        s=SofTracker();self.assertEqual(s.observe(16383,1000),1000);self.assertEqual(s.observe(0,1125),1125)
        self.assertEqual(s.observe(0,1200),1125);self.assertFalse(s.fresh(21125));self.assertIsNone(s.observe(20,3625))
    def test_sof_jitter_and_drift(self):
        for sign in (-1,1):
            s=SofTracker();s.observe(0,1000)
            for i in range(1,9):v=s.observe(i,1000+125*i+sign*2)
            self.assertEqual(v,2000+sign)
            s=SofTracker();s.observe(0,1000)
            for i in range(1,65):v=s.observe(i,1000+125*i+sign*12)
            self.assertEqual(v,9000+sign*12)
    def test_missing_and_backwards(self):
        s=SofTracker();s.observe(10,1000);self.assertIsNone(s.observe(11,999));self.assertEqual(s.observe(12,2000),2000)
    def test_invalid_transfer(self):
        for overrides in ({'ended':False},{'token_matches':False},{'tx_amount':7},{'rx_amount':8}):
            s=SamplePolicy();self.assertIsNone(s.accept(rx(),**(ARGS|overrides)));self.assertEqual(s.state,'fault')
        s=SamplePolicy();self.assertIsNone(s.accept(rx(ob=0),**ARGS));self.assertEqual(s.state,'fault')
    def test_3_successes_motion(self):
        s=SamplePolicy()
        for i in range(3):self.assertEqual(s.accept(rx(),**ARGS),(1,-1))
        self.assertEqual((s.state,s.active,s.repeats),('running',1600,0))
    def test_quality_lift_and_mode(self):
        for m,q,state,result in ((0x84,94,'wait_quality',None),(0x8c,100,'wait_lift',None),(0x80,100,'wait_mode',(1,-1))):
            s=SamplePolicy();self.assertEqual(s.accept(rx(m,q),**ARGS),result);self.assertEqual(s.state,state);self.assertIsNone(s.accept(rx(),**ARGS))
    def test_repeated_quality_pauses_and_no_replay(self):
        s=SamplePolicy()
        for i in range(15):self.assertEqual(s.accept(rx(4,100,0,0),**ARGS),(0,0))
        self.assertIsNone(s.accept(rx(4,100,0,0),**ARGS));self.assertEqual(s.state,'diagnose');self.assertIsNone(s.accept(rx(),**ARGS))
    def test_moving_constant_quality_does_not_pause(self):
        s=SamplePolicy()
        for i in range(2000):self.assertEqual(s.accept(rx(),**ARGS),(1,-1))
        self.assertEqual(s.state,'running')
if __name__=='__main__':unittest.main()
