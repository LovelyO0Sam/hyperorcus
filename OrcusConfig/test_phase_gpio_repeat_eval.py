import unittest
from phase_gpio_repeat_eval import summarize,gates,PLAN

def make(condition,low,n=100):
    rows=[]
    for i in range(n):
        payload=bytearray(47);payload[0]=1;payload[2:6]=(i*220).to_bytes(4,'big')
        payload[22:26]=(0 if i<low else 1<<8).to_bytes(4,'big')
        rows.append(dict(condition=condition,run_id='test',host_ms=str(i*200.),payload_hex=payload.hex()))
    return summarize(rows,condition,'test')

class RepeatEvalTests(unittest.TestCase):
    def test_pass_separate_numeric_gates(self):
        trials=[make(k,v) for k,v in zip(PLAN,(0,24,0,2,23,1))]
        g=gates(trials);self.assertTrue(g['original_threshold_numeric_pass']);self.assertTrue(g['lifted_contrast_numeric_pass'])
        self.assertFalse(g['frame_clock_verified']);self.assertFalse(g['signal_role_verified'])
    def test_cannot_replace_original_threshold_with_new_contrast(self):
        g=gates([make(k,v) for k,v in zip(PLAN,(0,16,0,0,22,0))])
        self.assertFalse(g['original_threshold_numeric_pass']);self.assertTrue(g['lifted_contrast_numeric_pass'])
    def test_lifted_no_contrast(self):
        g=gates([make(k,v) for k,v in zip(PLAN,(0,25,21,0,27,22))])
        self.assertTrue(g['original_threshold_numeric_pass']);self.assertFalse(g['lifted_contrast_numeric_pass'])
    def test_low_coverage_invalidates_gates(self):
        t=[make(k,v) for k,v in zip(PLAN,(0,25,0,0,25,0))]
        t[0]=make('idle',0,n=79)
        self.assertFalse(gates(t)['qualified'])
