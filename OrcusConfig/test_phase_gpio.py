import unittest
from phase_gpio import parse_payload,analyze

def row(tag,inputs,run,condition):
    p=bytearray([1,0])+tag.to_bytes(4,'big')+bytes(16)
    for val in inputs:p.extend(val.to_bytes(4,'big'))
    p.extend(bytes(9))
    return dict(run_id=run,condition=condition,payload_hex=p.hex())

class GPIOTests(unittest.TestCase):
    def test_layout(self):
        p=row(123,[1,2,3,4],'a','idle')['payload_hex']
        d=parse_payload(p)
        self.assertEqual(d['time_tag'],123)
        self.assertEqual(d['input'],{0:1,1:2,2:3,9:4})
    def test_candidates_and_duplicates(self):
        rows=[]
        for condition in ('idle','moving'):
            for n in range(2):
                for t in range(12):
                    val=(1<<9) if condition=='idle' or t%4==0 else 0
                    r=row(t,[val,0,0,0],f'{condition}{n}',condition)
                    rows.extend([r,r])
        d=analyze(rows)
        self.assertEqual([c['pin'] for c in d['candidates']],['P0.09'])
        self.assertFalse(d['frame_clock_verified'])
        self.assertEqual(d['runs']['idle0']['duplicate_tags'],12)
    def test_insufficient_runs_no_candidate(self):
        d=analyze([row(t,[512,0,0,0],'idle','idle') for t in range(10)]
                   +[row(t,[0,0,0,0],'moving','moving') for t in range(10)])
        self.assertEqual(d['candidates'],[])
    def test_wrap_and_bad_order(self):
        r=[row(t,[0]*4,'run','idle') for t in (0xffffffff,0)]
        self.assertEqual(analyze(r)['runs']['run']['distinct'],2)
        with self.assertRaises(ValueError):analyze(list(reversed(r)))
        with self.assertRaises(ValueError):parse_payload(bytes(47))
if __name__=='__main__':unittest.main()
