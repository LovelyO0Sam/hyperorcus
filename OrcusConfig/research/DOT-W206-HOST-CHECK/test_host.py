"""Pure host tests; neither HID enumeration nor feature requests are allowed in these tests."""
import contextlib
import io
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
import diag
def s(n, *, d=None, c=None, p=0, err=0, mode=3):
    return dict(frames=n,decoded=n if d is None else d,callbacks=n if c is None else c,
                errors=err,pending=p,mode=mode,auto_remaining=1,auto_retries_left=255)
def row(lo,hi,n,**kw):
    return dict(before=lo,after=hi,stats=s(n,**kw))
def run(argv, **kw):
    out,err=io.StringIO(),io.StringIO()
    with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err):
        rc=diag.main(argv,**kw)
    return rc,json.loads(out.getvalue()) if out.getvalue() else None,err.getvalue()
class Spec(unittest.TestCase):
    def test_reported_counts_for_idealized_60s_not_new_measurement(self):
        r=diag.window(s(0),s(479046),60)
        self.assertEqual(r["frames_hz"],7984.1)
        self.assertEqual(r["exposure_lock"],"not_measured")
        self.assertIsNone(r["usb_report_rate_hz"])
    def test_bounded_roundtrip(self):
        r=diag.analyze([row(0,.04,100),row(1,1.04,8100)])
        self.assertEqual(r["callbacks_hz"],8000)
        self.assertLess(r["frame_hz_bounds"][0],8000)
        self.assertGreater(r["frame_hz_bounds"][1],8000)
    def test_reset_must_not_become_gigahertz(self):
        r=diag.analyze([row(0,.01,8000),row(1,1.01,4)])
        self.assertEqual(r["status"],"inconclusive");self.assertIsNone(r["frames_hz"])
    def test_hidden_reset_with_non_decreasing_endpoints(self):
        r=diag.analyze([row(0,.01,100),row(1,1.01,8),row(2,2.01,200)])
        self.assertEqual(r["status"],"inconclusive")
    def test_actual_wrap_ambiguous_without_epoch(self):
        self.assertEqual(diag.window(s(0xfffffffe),s(4),.01)["status"],"inconclusive")
    def test_reject_negative_residual_not_a_loss_count(self):
        self.assertIn("negative_residual_not_a_reject_count",diag.window(s(10),s(11,d=13),1)["reasons"])
    def test_inactive_or_changed_mode(self):
        self.assertEqual(diag.analyze([row(0,.01,4),row(1,1.01,8,mode=2)])["status"],"inconclusive")
    def test_separately_check_all_counters(self):
        for k in diag.FIELDS:
            a,b=s(10),s(20);a[k]=30;b[k]=25
            self.assertIn("counter_decreased_reset_or_wrap:"+k,diag.window(a,b,1)["reasons"])
    def test_bad_intervals(self):
        for rows in ([row(0,1,1),row(.5,2,2)],[row(2,1,1),row(4,5,2)],[],[row(0,0,1),row(0,0,2)]):
            with self.assertRaises(diag.EvidenceError): diag.analyze(rows)
    def test_invalid_field_types(self):
        for v in [-1,2**32,3.5,True]:
            bad=s(5);bad["frames"]=v
            with self.assertRaises(diag.EvidenceError): diag.state(bad)
    def test_single_stats_not_fw_id(self):
        p=diag.describe(s(3));self.assertFalse(p["auto_fields_are_version_identifier"])
        self.assertEqual(p["firmware_version"],"unknown")
    def test_active_without_count_progress(self):
        r=diag.window(s(7),s(7),1);self.assertIn("no_observed_progress",r["reasons"])
    def test_legacy_rate_recomputed(self):
        obj=dict(start=s(10),finish=s(8010),interval=dict(seconds=1,estimated_frame_hz=543210))
        r=diag.inspect_monitor(obj);self.assertEqual(r["frames_hz"],8000)
        self.assertEqual(r["timing"],"legacy_rounded_elapsed_only")
    def test_monitor_entry_initial_host_stall(self):
        calls=[]; data=iter([s(50),s(2050)]); times=iter([0,.01,8,8.02,8.03])
        def factory():
            return (lambda:(calls.append("GET stats"),next(data))[1]), lambda:calls.append("close")
        rc,obj,_=run(["monitor","--live-wired","--seconds","1"],live_factory=factory,
                     clock=times.__next__,sleep=lambda _: self.fail("negative/lapsed deadline slept"))
        self.assertEqual(rc,0);self.assertEqual(obj["summary"]["samples"],2)
        self.assertEqual(calls,["GET stats","GET stats","close"])
    def test_monitor_get_error_closes(self):
        called=[]
        def fail():raise OSError("simulated timeout")
        rc,_,msg=run(["monitor","--live-wired"],live_factory=lambda:(fail,lambda:called.append("close")))
        self.assertEqual(rc,2);self.assertEqual(called,["close"]);self.assertIn("timeout",msg)
    def test_invalid_duration_does_not_open(self):
        self.assertEqual(run(["monitor","--live-wired","--seconds","0"],live_factory=lambda:self.fail("opened"))[0],2)
    def test_original_monitor_offline_getter_not_required(self):
        p=Path(__file__).with_name("fixture.json")
        rc,obj,_=run(["monitor","--input",str(p)],live_factory=lambda:self.fail("opened"))
        self.assertEqual(rc,0);self.assertEqual(obj["frames_hz"],8000)
    def test_control_commands_not_supported(self):
        for cmd in ("feed","reinit","stop","probe","compare"):
            with self.assertRaises(SystemExit),contextlib.redirect_stderr(io.StringIO()):
                diag.main([cmd,"--live-wired"],live_factory=lambda:self.fail("opened"))
    def test_powershell_utf16_and_utf8_bom_redirected_json(self):
        # Decode bytes like Windows 5.1 redirect (UTF-16), PS7 and other hosts.
        for enc in ("utf-16", "utf-8-sig", "utf-8"):
            raw=json.dumps(s(100)).encode(enc)
            with patch.object(Path,"read_bytes",return_value=raw):
                rc,obj,_=run(["stats","--input","ignored.json"], live_factory=lambda:self.fail("opened"))
                self.assertEqual(rc,0);self.assertEqual(obj["stats"]["frames"],100)
    def test_stats_entry_fake_only(self):
        rc,obj,_=run(["stats","--live-wired"],live_factory=lambda:(lambda:s(8),lambda:None))
        self.assertEqual(rc,0);self.assertEqual(obj["stats"]["frames"],8)
    def test_old_monitor_failure_reproduced_in_original_function(self):
        # Only the AST definitions interval/monitor, never import the native backend.
        import ast, hashlib
        src=Path(__file__).resolve().parents[2]/"release"/"W206-R38-EXPERIMENTAL"/"Tools"/"w167_diag.py"
        b=src.read_bytes();self.assertEqual(hashlib.sha256(b).hexdigest(),diag.PIN)
        tree=ast.parse(b); tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ("monitor","interval")]
        class Clock:
            def __init__(self):self.seq=iter([0,.01,8])
            def perf_counter(self):return next(self.seq)
        ns=dict(time=Clock(),wait_active=lambda _:None,stats=lambda _:s(50))
        exec(compile(tree,"original-host-only","exec"),ns)
        with self.assertRaises(UnboundLocalError):ns["monitor"](None,1)
        old=ns["interval"](s(8000),s(4),1)
        self.assertEqual(old["estimated_frame_hz"],4294959300.)
if __name__=="__main__":
    unittest.main(verbosity=2)
