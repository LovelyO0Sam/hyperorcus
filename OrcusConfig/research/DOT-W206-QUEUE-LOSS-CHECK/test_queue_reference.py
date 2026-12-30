import itertools, unittest
from queue_reference import Queue,Sample


def runs(items):
    out=[]
    for status, group in itertools.groupby(items, key=lambda x:x.status):
        v=list(group)
        out.append((status,sum(x.x for x in v),sum(x.y for x in v)))
    return out

class QueueTests(unittest.TestCase):
    def test_bounded_retry(self):
        for pattern,depth,capacity in itertools.product(range(4), (1,8,9,16,17,65), (1,2,8)):
            items=[]; output=[]; q=Queue(capacity)
            for i in range(depth):
                status=(0,8,128,136)[i%4] if pattern==1 else 128
                x=(i+1) if pattern<2 else 20000 if pattern==2 else 20000*(-1 if i%2 else 1)
                y=-(i+2) if pattern<2 else -x
                items.append(Sample(status,x,y))
            for s in items:
                snapshot=tuple(q.items)
                if not q.offer(s):
                    self.assertEqual(tuple(q.items),snapshot)
                    output.append(q.take()) # abstract consumer capacity, not a real device guarantee
                    self.assertTrue(q.offer(s))
                self.assertLessEqual(len(q.items),capacity)
            while q.items: output.append(q.take())
            self.assertEqual(runs(output),runs(items))
    def test_refusal_immutable(self):
        q=Queue(1); self.assertTrue(q.offer(Sample(0,32767,-32768)))
        self.assertFalse(q.offer(Sample(0,1,-1)))
        self.assertEqual(q.take(),Sample(0,32767,-32768))
    def test_status_change(self):
        q=Queue(1); q.offer(Sample(0,1,1)); self.assertFalse(q.offer(Sample(8,2,2)))
        self.assertEqual(q.take(),Sample(0,1,1))
    def test_no_alias(self):
        q=Queue(1); s=Sample(1,12,-3); q.offer(s); q.offer(Sample(1,3,-1))
        self.assertEqual(s,Sample(1,12,-3)); self.assertEqual(q.take(),Sample(1,15,-4))

if __name__=='__main__': unittest.main()
