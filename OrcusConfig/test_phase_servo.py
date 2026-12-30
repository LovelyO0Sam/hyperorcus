import random,statistics,unittest
from phase_servo import RFServo,wrap,planning_bound,PERIOD

class ServoTests(unittest.TestCase):
    def armed(self,target=40):
        s=RFServo(target);s.arm('one',verified_reference=True);return s

    def test_default_off_reference_and_limited_actuator(self):
        s=RFServo(40)
        self.assertIsNone(s.observe('one',1,30))
        with self.assertRaises(ValueError):s.arm('one',verified_reference=False)
        with self.assertRaises(ValueError):s.arm('one',transport='wired',verified_reference=True)
        s.arm('one',verified_reference=True)
        p=None
        for i in range(32):
            p=s.observe('one',i,25)
            if p is not None:break
        self.assertIsNotNone(p)
        self.assertEqual(p.stretch_us,4)
        applied_slot=p.issued_slot+1
        self.assertFalse(s.acknowledge('wrong',p.id,applied_slot,applied=True))
        self.assertTrue(s.acknowledge('one',p.id,applied_slot,applied=True))
        self.assertFalse(s.acknowledge('one',p.id,applied_slot+1,applied=True))

    def test_pending_loss_does_not_repeat_or_rearm_same_epoch(self):
        s=self.armed();p=None
        for i in range(80):
            q=s.observe('one',i,30)
            if q is not None:
                self.assertIsNone(p);p=q
        self.assertIsNotNone(p)
        self.assertFalse(s.enabled)
        self.assertEqual(s.state,'ack_timeout')
        self.assertFalse(s.acknowledge('one',p.id,81,applied=True))
        with self.assertRaises(ValueError):s.arm('one',verified_reference=True)
        s.arm('two',verified_reference=True)
        self.assertTrue(s.enabled)

    def test_positive_drift_cannot_be_corrected_with_large_wrap(self):
        s=self.armed();proposals=[]
        for i in range(2000):
            p=s.observe('one',i,(40+i*.025)%PERIOD)
            if p:proposals.append(p)
        self.assertFalse(proposals)
        self.assertEqual(s.state,'outside_window')

    def test_gap_holdover_recovery_and_stale(self):
        s=self.armed()
        for i in range(40):s.observe('one',i,40)
        self.assertEqual(s.state,'tracking')
        for i in range(40,60):self.assertIsNone(s.observe('one',i,None))
        self.assertEqual(s.state,'holdover')
        self.assertIsNone(s.observe('old',60,30))
        self.assertIsNone(s.observe('one',59,30))
        for i in range(60,100):s.observe('one',i,40)
        self.assertEqual(s.state,'tracking')

    def test_negative_drift_noise_and_missing_samples(self):
        for seed in range(3):
            s=self.armed();rng=random.Random(seed);phase=34;p=None;errors=[]
            last_issue=None
            for i in range(4000):
                if p:
                    phase=(phase+p.stretch_us)%PERIOD
                    self.assertTrue(s.acknowledge('one',p.id,i,applied=True))
                    p=None
                phase=(phase-.025)%PERIOD # synthetic receiver/host -200ppm
                real=wrap(phase-40)
                noise=rng.uniform(-.4,.4)
                observed=(phase+noise+(12 if i%251==0 else 0))%PERIOD
                p=s.observe('one',i,None if i%19==0 else observed)
                if p:
                    self.assertTrue(1<=p.stretch_us<=4)
                    if last_issue is not None:self.assertGreaterEqual(i-last_issue,32)
                    last_issue=i
                if i>=300:errors.append(abs(real))
            self.assertTrue(s.enabled)
            self.assertLessEqual(sorted(errors)[int(.99*len(errors))],3.0)
            self.assertGreater(s.stats['applied'],20)
            self.assertGreater(s.stats['invalid'],0)
            self.assertGreater(s.stats['phase_jumps'],0)

    def test_planning_bound(self):
        self.assertIsNone(planning_bound([30]*999,[0]*1000))
        r=planning_bound([40]*1000,[0]*1000)
        self.assertEqual(r['latest_arrival_bound_us'],77)
        self.assertIsNone(planning_bound([120]*1000,[0]*1000))
if __name__=='__main__':unittest.main()
