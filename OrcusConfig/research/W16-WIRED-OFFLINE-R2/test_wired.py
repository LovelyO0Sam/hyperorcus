import unittest
from dataclasses import replace
from wired_supervisor import Proof,ORCUS_W15,Budget,WiredShadow

# Synthetic fixture: 16 ticks/us; not a measured ORCUS schedule.
B=Budget(period=2000,rise=320,fall=1056,read=1200,write_max=72,read_max=168,
         cs_rearm=8,publish=168,reserve=32,dispatch_jitter=8,stall_limit=3,restore_max=2200)
MOCK=Proof(True,True,True,True,True)
FLAGS=dict(wired=True,awake=True,exclusive=True,now=0)
def start(b=B,now=0):
    c=WiredShadow(b); assert c.enable(MOCK,**(FLAGS|dict(now=now)))
    return c
def cycle(c,t,f):
    assert c.sof(t)
    for name,offset,delay in [('rise',c.b.rise,32),('fall',c.b.fall,32),('read',c.b.read,80)]:
        k=c.poll(t+offset); assert k and k[-1]==name
        ok=c.end(k,t+offset+delay,independent_frame=f)
        if name!='read': assert ok
    return ok
class TestWired(unittest.TestCase):
    def test_default_off_and_all_gates(self):
        c=WiredShadow(B); self.assertFalse(c.enable(ORCUS_W15,**FLAGS))
        self.assertIsNone(c.poll(0));self.assertFalse(c.sof(0))
        for field in vars(MOCK):
            self.assertFalse(c.enable(replace(MOCK,**{field:False}),**FLAGS))
        for key in ('wired','awake','exclusive'):
            self.assertFalse(c.enable(MOCK,**(FLAGS|{key:False})))
        self.assertEqual(c.state,'native')
    def test_budget_impossible(self):
        for kw in (dict(cs_rearm=440),dict(publish=610),dict(stall_limit=0),dict(restore_max=0),
                   dict(read_max=-1),dict(rise=True)):
            with self.assertRaises(ValueError):replace(B,**kw)
    def test_stationary_and_rollover(self):
        # Coordinates have no input to the watchdog. Frame identity is independent of motion.
        c=start(now=2**32-80)
        for i,f in enumerate([65534,65535,0,1,2]):self.assertTrue(cycle(c,2**32-80+i*2000,f))
        self.assertEqual((c.samples,c.stops),(5,0))
    def test_stall_and_no_automatic_reenable(self):
        c=start()
        for i in range(3):self.assertTrue(cycle(c,i*2000,11))
        self.assertFalse(cycle(c,6000,11));self.assertEqual(c.last_reason,'frame stalled')
        self.assertEqual(c.recover(7400,bus_quiescent=True),'request verified factory restore')
        self.assertIsNone(c.recover(7420,bus_quiescent=True))
        self.assertEqual(c.recover(7450,bus_quiescent=True,factory_restored=True),'native confirmed')
        self.assertIsNone(c.poll(8000));self.assertFalse(c.sof(8000))
    def test_missing_or_reverse_independent_id(self):
        for f in (None,False,-1,65536,5,6+0x8000):
            c=start();self.assertTrue(cycle(c,0,6));self.assertFalse(cycle(c,2000,f))
            self.assertEqual((c.state,c.samples),('drain',1))
    def test_busy_missed_and_detach(self):
        for reason in ('busy','missed','detach','sleep','unclocked','bus_loss'):
            c=start();c.sof(100)
            if reason=='busy': c.poll(420,bus_granted=False)
            elif reason=='missed':c.poll(429)
            elif reason=='bus_loss':self.assertTrue(c.poll(420));c.poll(421,bus_granted=False)
            else:c.sof(101,**{{'detach':'wired','sleep':'awake','unclocked':'clock_valid'}[reason]:False})
            self.assertEqual(c.state,'drain');self.assertIsNone(c.poll(2000))
    def test_no_catchup(self):
        for t in (0,1999,2001,4000):
            c=start();self.assertTrue(cycle(c,0,12));self.assertFalse(c.sof(t));self.assertEqual(c.state,'drain')
        c=start();self.assertTrue(cycle(c,0,12));c.poll(2001);self.assertEqual(c.last_reason,'SOF timeout')
    def test_end_once_owner(self):
        c=start();c.sof(0);k=c.poll(320)
        self.assertIsNone(c.poll(321))
        self.assertFalse(c.end((0,0,'other'),330));self.assertEqual(c.active[0],k)
        self.assertTrue(c.end(k,340));self.assertFalse(c.end(k,345))
        self.assertIsNone(c.poll(400));self.assertEqual(c.state,'fall')
    def test_aborted_mid_pair_requires_restore(self):
        c=start();c.sof(0);k=c.poll(320);self.assertTrue(c.end(k,360))
        c.stop('suspend');self.assertIsNone(c.poll(1056))
        self.assertIsNone(c.recover(1500,bus_quiescent=False))
        self.assertEqual(c.recover(1501,bus_quiescent=True),'request verified factory restore')
        self.assertIsNone(c.recover(1502,bus_quiescent=True))
        self.assertEqual(c.recover(1503,bus_quiescent=True,factory_restored=True),'native confirmed')
        self.assertTrue(c.enable(MOCK,**FLAGS));self.assertTrue(c.sof(2000))
        k2=c.poll(2320);self.assertNotEqual(k,k2)
        self.assertFalse(c.end(k,2321));self.assertEqual(c.active[0],k2)
    def test_bounded_timeout_but_not_force_bus_release(self):
        for grant in (False,True):
            c=start();c.sof(0);k=c.poll(320);c.poll(393)
            self.assertEqual(c.last_reason,'SPI completion timeout')
            result=c.recover(400,bus_quiescent=grant)
            self.assertEqual(result,'request verified factory restore' if grant else None)
            self.assertFalse(c.end(k,401))
            self.assertEqual(c.recover(2600,bus_quiescent=grant),'manual recovery required')
            self.assertFalse(c.enable(MOCK,**FLAGS));self.assertIsNone(c.poll(9999))
    def test_invalid_clock_transfer_and_late_end(self):
        for t,ok in ((319,True),(320,True),(353,False),(393,True)):
            c=start();c.sof(0);k=c.poll(320)
            self.assertFalse(c.end(k,t,ok=ok));self.assertEqual(c.state,'drain')
    def test_usb_unplug_during_each_stage(self):
        for n in range(6):
            c=start();c.sof(0)
            for idx,offset in enumerate((320,1056,1200)):
                k=c.poll(offset)
                if n==idx*2: break
                self.assertTrue(c.end(k,offset+40,independent_frame=1))
                if n==idx*2+1: break
            c.stop('disconnect');self.assertIsNone(c.poll(2000))
            self.assertEqual(c.state,'drain')
    def test_initial_sof_deadline(self):
        for now in (0,1000000,2**32):
            c=start(now=now); c.poll(now+B.period+1)
            self.assertEqual((c.state,c.last_reason),('drain','SOF timeout'))
            c=start(now=now); self.assertFalse(c.sof(now+B.period+1))
            self.assertEqual(c.state,'drain')
    def test_skip_is_not_lock(self):
        for f in (12,13,20):
            c=start(); self.assertTrue(cycle(c,0,10));self.assertFalse(cycle(c,B.period,f))
            self.assertEqual((c.state,c.last_reason,c.samples),('drain','skipped exposure frame',1))
    def test_enable_time_anchors_recovery(self):
        c=start(now=1000000); c.stop('disconnect')
        self.assertEqual(c.recover(1000001,bus_quiescent=True),'request verified factory restore')
        self.assertEqual(c.recover(1000002,bus_quiescent=True,factory_restored=True),'native confirmed')
        for now in (None,-1,False):
            self.assertFalse(WiredShadow(B).enable(MOCK,**(FLAGS|dict(now=now))))
if __name__=='__main__':unittest.main(verbosity=2)
