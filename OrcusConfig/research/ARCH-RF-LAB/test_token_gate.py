"""Run: python -B test_token_gate.py . Only generated host timing data."""
import unittest
import token_gate
def make(case, n=3):
    # Generate already sorted events in bounded space. First IN at 1011, next 1135.
    delayed = case != "ok"
    for i in range(n):
        sof = 1000 + 125*i
        off = 1 if i == 0 else 0
        tok = sof+10+off
        def ev(t, k, **kw): return dict(time_us=t, event=k, **kw)
        yield ev(sof, "sof")
        yield ev(tok-10, "ready", endpoint="motion", report_id=str(i), expected_token_id=str(i))
        if i == 1 and case == "equal_before":
            yield ev(tok, "data_ack", endpoint="motion", token_id="0", report_id="0")
        yield ev(tok, "host_in", endpoint="motion", token_id=str(i))
        if i == 1 and case in ("cross", "equal_after"):
            yield ev(tok+(0.25 if case=="cross" else 0), "data_ack", endpoint="motion", token_id="0",report_id="0")
        if i or not delayed:
            yield ev(tok+0.5, "data_ack", endpoint="motion", token_id=str(i), report_id=str(i))
    yield ev(1000+n*125,"sof")
class T(unittest.TestCase):
    def test_ok_matches_reference(self):
        self.assertEqual(token_gate.inspect(make("ok"),10,"lab"),token_gate._v.inspect(make("ok"),10,"lab"))
    def test_cross(self):
        self.assertEqual(token_gate._v.inspect(make("cross"),10,"lab")["faults"],{})
        fix=token_gate.inspect(make("cross"),10,"lab")
        self.assertEqual(fix["faults"],{"ack_not_for_current_motion_in":1})
    def test_both_orders_equal(self):
        for k in ("equal_before","equal_after"):
            self.assertTrue(token_gate.inspect(make(k),10,"lab")["faults"])
    def test_full_traces(self):
        self.assertTrue(token_gate.inspect(make("ok",24000),10,"lab")["passed"])
        self.assertTrue(token_gate._v.inspect(make("cross",24000),10,"lab")["passed"])
        out=token_gate.inspect(make("cross",24000),10,"lab")
        self.assertFalse(out["passed"])
        self.assertIsNone(out["zero_slip_95_upper_iid"])
if __name__=="__main__": unittest.main()
