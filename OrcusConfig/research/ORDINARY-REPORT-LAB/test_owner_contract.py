import unittest
from struct import pack,unpack
from owner_contract import OrderedOwner,Report

def r(epoch,i,b=1,w=0,x=1,y=-1):
    return Report(epoch,i,pack("<BbhhBB",b,w,x,y,0,0))

def transfer(q):
    item=q.service(q.epoch)
    if item is None:return None
    token,p=item
    assert q.submit_result(token,True)=="IN_FLIGHT"
    assert q.complete(token,"delivered")=="RETIRED_ONCE"
    return token,p

class T(unittest.TestCase):
    def test_25_then_release(self):
        for w in (-1,1):
            q=OrderedOwner()
            original=[r(1,k,x=k+1,y=-k-1) for k in range(25)]
            for p in original:self.assertEqual(q.offer(p),"ADMITTED")
            token,data=q.service(1);q.submit_result(token,True)
            saved=q.ring[0]
            last=r(1,25,b=0,w=w,x=77,y=-48)
            self.assertEqual(q.offer(last),"DEFERRED_RETAINED")
            self.assertNotIn((1,25),q.source_released)
            self.assertEqual(q.ring[0],saved)
            self.assertEqual(q.offer(r(1,26)),"BACKPRESSURE")
            self.assertEqual(q.complete(token,"delivered"),"RETIRED_ONCE")
            self.assertIn((1,25),q.source_released)
            while q.ring:transfer(q)
            self.assertEqual([p[2] for p in q.completed],[p.payload for p in original+[last]])
            b,v,x,y,*_=unpack("<BbhhBB",q.completed[-1][2])
            self.assertEqual((b,v,x,y),(0,w,77,-48))
    def test_retry_and_order(self):
        q=OrderedOwner(2)
        a,b,c,d=[r(1,k) for k in range(4)]
        self.assertEqual(q.offer(a),"ADMITTED");self.assertEqual(q.offer(b),"ADMITTED")
        t,p=q.service(1);self.assertEqual(q.offer(c),"DEFERRED_RETAINED")
        self.assertEqual(q.offer(d),"BACKPRESSURE")
        self.assertEqual(q.submit_result(t,False),"RETRY_ON_VALID_WAKE")
        self.assertEqual(q.complete(t,"delivered"),"STALE_OR_INVALID")
        t2,p2=q.service(1);self.assertNotEqual(t,t2);self.assertEqual(p,p2)
        q.submit_result(t2,True)
        self.assertEqual(q.complete(t,"delivered"),"STALE_OR_INVALID")
        self.assertEqual(q.complete(t2,"delivered"),"RETIRED_ONCE")
        self.assertEqual(q.offer(d),"DEFERRED_RETAINED")
        while q.ring:transfer(q)
        self.assertEqual([v[1] for v in q.completed],list(range(4)))
        self.assertEqual(q.source_released,[(1,k) for k in range(4)])
    def test_definite_non_delivery_only(self):
        q=OrderedOwner();q.offer(r(1,0));t,_=q.service(1);q.submit_result(t,True)
        self.assertEqual(q.complete(t,"not_delivered"),"RETRY_ON_VALID_WAKE")
        self.assertEqual(len(q.ring),1);self.assertFalse(q.completed)
        self.assertNotEqual(transfer(q)[0],t)
        self.assertEqual(len(q.completed),1)
    def test_reset_and_stale_completion(self):
        q=OrderedOwner(1)
        q.offer(r(1,0));t,p=q.service(1);q.submit_result(t,True)
        q.offer(r(1,1));abandoned=q.reset_transport_epoch()
        self.assertEqual(abandoned["abandoned_ring_reports"],[(1,0)])
        self.assertEqual(abandoned["retained_source_abandoned"],(1,1))
        self.assertTrue(abandoned["delivery_unresolved"])
        self.assertEqual(q.offer(r(1,2)),"STALE_SOURCE")
        self.assertIsNone(q.service(1))
        q.offer(r(2,0));u,data=q.service(2);q.submit_result(u,True)
        self.assertEqual(data,p)
        self.assertEqual(q.complete(t,"delivered"),"STALE_OR_INVALID")
        self.assertEqual(q.complete(u,"delivered"),"RETIRED_ONCE")
        self.assertEqual(q.complete(u,"delivered"),"STALE_OR_INVALID")
        self.assertEqual([x[:2] for x in q.completed],[(2,0)])
    def test_unresolved_completion_quarantine(self):
        q=OrderedOwner(1)
        q.offer(r(1,0));t,_=q.service(1);q.submit_result(t,True)
        q.offer(r(1,1))
        self.assertEqual(q.complete(t,"unknown"),"NEEDS_LIFECYCLE_RESOLUTION")
        self.assertIsNone(q.service(1));self.assertEqual(q.offer(r(1,2)),"BACKPRESSURE")
        self.assertEqual(q.complete(t,"delivered"),"NEEDS_LIFECYCLE_RESOLUTION")
        self.assertFalse(q.completed)
        self.assertTrue(q.reset_transport_epoch()["delivery_unresolved"])
    def test_no_overtake_or_duplicate_ids(self):
        q=OrderedOwner(1)
        self.assertEqual(q.offer(r(1,1)),"ADMITTED")
        self.assertEqual(q.offer(r(1,1)),"NON_MONOTONIC")
        self.assertEqual(q.offer(r(1,2)),"DEFERRED_RETAINED")
        self.assertEqual(q.offer(r(1,3)),"BACKPRESSURE")
        transfer(q);transfer(q)
        self.assertEqual([v[1] for v in q.completed],[1,2])
if __name__=="__main__":unittest.main()
