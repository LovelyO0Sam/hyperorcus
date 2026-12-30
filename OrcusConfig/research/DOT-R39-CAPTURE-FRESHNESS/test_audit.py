import unittest
from audit import ordered_schedules,replay,admit

class Tests(unittest.TestCase):
    def test_interleavings(self):
        rows=[replay(s) for s in ordered_schedules()]
        self.assertEqual(len(rows),3)
        self.assertEqual(sum(r['wrong_identity']>0 for r in rows),1)
        self.assertEqual(sum(r['missing']>0 for r in rows),2)
    def test_normal(self):
        r=replay(('capture_A','read_A','clear_A','capture_B','read_B','clear_B'))
        self.assertEqual((r['wrong_identity'],r['missing']),(0,0))
    def test_unknown(self):
        self.assertIsNone(admit('A',None,None))
    def test_late(self):
        self.assertIsNone(admit('A',('B',22),None))
    def test_duplicate(self):
        self.assertIsNone(admit('A',('A',20),'A'))
    def test_fresh(self):
        self.assertEqual(admit('B',('B',22),'A'),22)

if __name__=='__main__':unittest.main()
