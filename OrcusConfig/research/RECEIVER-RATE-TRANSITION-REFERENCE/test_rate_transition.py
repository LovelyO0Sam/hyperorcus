"""Five small functional tests of the new rate-transition reference."""
import unittest
from struct import pack,unpack
from rate_transition import RateTransition,Report

def r(q,n,b=0,w=0,x=0,y=0):
    return Report(q.transport_epoch,n,pack("<BbhhBB",b,w,x,y,0,0))
def event(q,serial,ready=True,gen=None,kind=None,epoch=None):
    return q.service_event(kind=q.service_kind if kind is None else kind,
        transport_epoch=q.transport_epoch if epoch is None else epoch,
        rate_generation=q.rate_generation if gen is None else gen,
        serial=serial,ready=ready)
def delivered(q,item):
    t,p=item
    assert q.submission_result(t,"accepted")=="IN_FLIGHT"
    assert q.completion(t,"delivered")=="RETIRED_ONCE"
    return p

class RateTransitionTests(unittest.TestCase):
    def test_8k_to_4k_failed_old_press_then_release(self):
        # Known original conditional counterexample has A press, C release.
        # Single queue retains A before later C instead of C winding up first.
        q=RateTransition(8000)
        a=r(q,1,b=1,w=1,x=11,y=-7);c=r(q,2,b=0,w=-1,x=3,y=5)
        self.assertEqual(q.offer(a),"ADMITTED")
        t,p=event(q,0);self.assertEqual(p,a.payload)
        self.assertEqual(q.submission_result(t,"definitely_not_accepted"),"RETRY_ON_VALID_WAKE")
        old=q.rate_generation;ep=q.transport_epoch
        self.assertTrue(q.change_rate(4000));self.assertEqual(q.transport_epoch,ep)
        self.assertEqual(q.offer(c),"ADMITTED")
        self.assertIsNone(event(q,1,gen=old,kind="qualified_direct_ready"))
        self.assertEqual(q.tick,0)
        self.assertIsNone(event(q,0))
        retry,p=event(q,1);self.assertNotEqual(t,retry);self.assertEqual(retry[:2],t[:2])
        self.assertEqual(delivered(q,(retry,p)),a.payload)
        self.assertIsNone(event(q,2))
        self.assertEqual(delivered(q,event(q,3)),c.payload)
        self.assertEqual([x[1] for x in q.owner.completed],[1,2])
        self.assertEqual([x[2] for x in q.owner.completed],[a.payload,c.payload])
        self.assertEqual(unpack("<BbhhBB",q.owner.completed[-1][2])[:4],(0,-1,3,5))
    def test_4k_to_8k_keep_old_inflight_and_pending_order(self):
        q=RateTransition(4000)
        a,b,c=(r(q,1,b=1,x=5),r(q,2,b=1,w=1,x=3),r(q,3,b=0,w=-1,y=8))
        q.offer(a);q.offer(b);self.assertIsNone(event(q,0))
        token,p=event(q,1);q.submission_result(token,"accepted")
        old=q.rate_generation;epoch=q.transport_epoch
        self.assertTrue(q.change_rate(8000));self.assertEqual(q.transport_epoch,epoch)
        self.assertEqual(q.offer(c),"ADMITTED");self.assertEqual(q.tick,0)
        self.assertIsNone(event(q,2,gen=old,kind="qualified_software_slot"))
        # Even qualified current direct service cannot bypass the old in-flight owner.
        self.assertIsNone(event(q,0))
        self.assertEqual(q.completion(token,"delivered"),"RETIRED_ONCE")
        self.assertEqual(delivered(q,event(q,1)),b.payload)
        self.assertEqual(delivered(q,event(q,2)),c.payload)
        self.assertEqual([x[2] for x in q.owner.completed],[a.payload,b.payload,c.payload])
    def test_4k_1k_and_1k_4k_reset_partial_tick(self):
        for old,new,prior,new_count in ((4000,1000,1,8),(1000,4000,5,2)):
            with self.subTest(old=old,new=new):
                q=RateTransition(old);a=r(q,1,b=1,w=-1);q.offer(a)
                for i in range(prior):self.assertIsNone(event(q,i))
                self.assertEqual(q.tick,prior)
                g=q.rate_generation;q.change_rate(new)
                self.assertEqual(q.tick,0)
                self.assertEqual(q.rate_generation,g+1)
                for i in range(new_count-1):
                    self.assertIsNone(event(q,i))
                    # Same effective-rate request does not reset phase.
                    if i==0:
                        self.assertFalse(q.change_rate(new))
                        self.assertEqual(q.tick,1)
                        self.assertEqual(q.rate_generation,g+1)
                item=event(q,new_count-1);self.assertEqual(delivered(q,item),a.payload)
                self.assertEqual(q.tick,0)
    def test_empty_queue_no_phantom_and_no_banked_credit(self):
        q=RateTransition(4000)
        for i in range(5):self.assertIsNone(event(q,i))
        self.assertEqual(q.tick,1)
        q.change_rate(1000);self.assertEqual(q.tick,0)
        for i in range(3):self.assertIsNone(event(q,i))
        self.assertEqual(q.tick,3);self.assertEqual(q.owner.completed,[])
        a=r(q,1,b=0,w=2);q.offer(a)
        self.assertIsNone(event(q,2))  # duplicate slot serial, no extra tick
        self.assertEqual(q.tick,3)
        for i in range(3,7):self.assertIsNone(event(q,i))
        # First new scheduled opportunity may be skipped if endpoint is not ready.
        self.assertIsNone(event(q,7,ready=False));self.assertEqual(q.tick,0)
        for i in range(8,15):self.assertIsNone(event(q,i))
        self.assertEqual(delivered(q,event(q,15)),a.payload)
        self.assertEqual(len(q.owner.completed),1)
    def test_transition_during_submission_and_ambiguous_completion(self):
        q=RateTransition(8000);a,b=r(q,1,b=1),r(q,2,b=0)
        q.offer(a);q.offer(b)
        token,p=event(q,0)
        q.change_rate(4000)
        self.assertIsNone(event(q,0));self.assertIsNone(event(q,1))
        # Mode change does not discard an old attempt awaiting its result.
        self.assertEqual(q.submission_result(token,"definitely_not_accepted"),"RETRY_ON_VALID_WAKE")
        self.assertIsNone(event(q,2));retry,x=event(q,3)
        self.assertEqual(x,a.payload);self.assertNotEqual(retry,token)
        self.assertEqual(q.submission_result(retry,"accepted"),"IN_FLIGHT")
        self.assertEqual(q.completion(retry,"unknown"),"NEEDS_LIFECYCLE_RESOLUTION")
        q.change_rate(8000)
        self.assertIsNone(event(q,0));self.assertEqual(q.owner.completed,[])
        self.assertEqual(q.completion(retry,"delivered"),"NEEDS_LIFECYCLE_RESOLUTION")
        self.assertEqual(q.offer(r(q,3,b=1)),"BACKPRESSURE")
        # Distinct uncertainty at the submission boundary also cannot retry.
        q2=RateTransition(8000);q2.offer(r(q2,1));t,_=event(q2,0)
        self.assertEqual(q2.submission_result(t,"unknown"),"NEEDS_LIFECYCLE_RESOLUTION")
        q2.change_rate(4000)
        for i in (0,1,2,3):self.assertIsNone(event(q2,i))
        self.assertEqual(q2.submission_result(t,"definitely_not_accepted"),"NEEDS_LIFECYCLE_RESOLUTION")
        self.assertEqual(q2.owner.completed,[])
if __name__=="__main__":unittest.main()
