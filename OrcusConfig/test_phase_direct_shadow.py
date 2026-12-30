import unittest
from phase_direct_shadow import ShadowEndpoint, ShadowPLL, simulate


class BridgeTests(unittest.TestCase):
    def test_drift(self):
        self.assertEqual(len(simulate()),2)

    def test_stale_ack_and_pause(self):
        p=ShadowPLL(72,'one')
        self.assertIsNone(p.frame(0,80))
        token=p.frame(125,205)
        self.assertTrue(token)
        self.assertIsNone(p.frame(250,330))
        self.assertFalse(p.confirm(('two',*token[1:])))
        self.assertTrue(p.confirm(token))
        self.assertFalse(p.confirm(token))
        self.assertIsNone(p.frame(30000,30080))
        self.assertIsNone(p.frame(30125,30205,capable=False))
        self.assertFalse(p.locked)

    def test_outlier_and_late_sof(self):
        p=ShadowPLL(72,'one')
        for i in range(8):
            self.assertIsNone(p.frame(i*125,i*125+72))
        self.assertTrue(p.locked)
        self.assertIsNone(p.frame(1000,1100))
        self.assertTrue(p.locked)
        self.assertIsNone(p.frame(1135,1200))
        self.assertFalse(p.locked)

    def test_clicks_retry_overflow_and_suspend(self):
        e=ShadowEndpoint()
        arm=lambda: e.arm(active=True,sof_valid=True,fifo_ready=True)
        for report in [(0,32000,1,120),(0,2000,2,12),(1,0,0,0),(0,0,0,0)]:
            self.assertTrue(e.put(*report))
        for a,b,c in [(False,True,True),(True,False,True),(True,True,False)]:
            self.assertIsNone(e.arm(active=a,sof_valid=b,fifo_ready=c))
        first=arm()
        self.assertIsNone(arm())
        self.assertTrue(e.complete(False))
        self.assertEqual(arm(),first)
        seen=[first]
        while e.complete(True) and e.pending:
            seen.append(arm())
        self.assertEqual([x[0] for x in seen],[0,0,1,0])
        self.assertEqual([sum(x) for x in list(zip(*seen))[1:]],[34000,3,132])

    def test_backpressure(self):
        e=ShadowEndpoint()
        for i in range(16):
            self.assertTrue(e.put(i%2,0,0,0))
        self.assertFalse(e.put(0,0,0,0))

    def test_full_queue_split_retry(self):
        e=ShadowEndpoint()
        arm=lambda: e.arm(active=True,sof_valid=True,fifo_ready=True)
        for i in range(16):
            self.assertTrue(e.put(i%2,40000 if i==0 else 0,0,0))
        first=arm()
        for _ in range(3):
            self.assertTrue(e.complete(False))
            self.assertEqual(len(e.pending),16)
            self.assertFalse(e.put(0,0,0,0))
            self.assertEqual(arm(),first)
        self.assertTrue(e.complete(True))
        self.assertEqual(arm(),(0,7233,0,0))
