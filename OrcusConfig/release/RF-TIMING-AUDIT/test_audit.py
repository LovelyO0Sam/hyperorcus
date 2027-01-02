"""Read-only standard-library regression suite. No device or firmware I/O."""
import unittest
from collections import Counter
from copy import deepcopy
from pathlib import Path
from decimal import Decimal as D
import csv
import json
import subprocess
import sys

import audit
import reference_r39 as legacy
from reference_fixtures import make

N=audit.MIN_SAMPLES
def meta(**kw):
    m=dict(schema_version=1, clock_basis="common_monotonic_capture_relative",
           time_unit="us", timestamp_semantics=dict(audit.SEMANTICS),
           all_motion_in_observed=True, trace_kind="synthetic",
           trial_margin_us=10, port="test-port",clock_id="test-clock",
           timestamp_uncertainty_us="0")
    m.update(kw)
    return m

def norm(events, n, phase=3, clock_id="test-clock", guard=True):
    # Legacy generator ends with the next SOF but no actual IN. The added
    # guard row is an explicit synthetic event, not reconstructed from SOF.
    for e in events:
        row={k:"" for k in audit.FIELDS}
        row.update(e)
        row["clock_id"]=clock_id
        yield row
    if guard:
        row={k:"" for k in audit.FIELDS}
        row.update(time_us=1000+n*125+phase,event="host_in",endpoint="motion",
                   token_id="guard",clock_id=clock_id)
        yield row

def corrupted(n,case="cross"):
    # Match ARCH-RF-LAB false positive: first IN 1011, next actual IN 1135.
    ev=make(10,phase=10,n=n)
    for r in ev:
        if r.get("token_id")=="0" and r["event"]=="host_in":
            r["time_us"]+=1
        if r.get("report_id")=="r0" and r["event"]=="ready":
            r["time_us"]+=1
        if r.get("report_id")=="r0" and r["event"]=="data_ack":
            r["time_us"]={"cross":1135.25,"tie":1135.0,"uncertain":1134.95,"ok":1011.5}[case]
    return sorted(ev,key=lambda r:r["time_us"])

class Regression(unittest.TestCase):
    def test_legacy_clean_guard(self):
        # Actual R39 clean fixture; previous parser passes (no guard).
        raw=make(10,n=N)
        self.assertTrue(legacy.inspect(raw,10,"test-port")["passed"])
        no_guard=audit.audit(norm(raw,N,guard=False),meta())
        self.assertFalse(no_guard["passed"])
        self.assertEqual(no_guard["strict_order_report_count"],N-1)
        self.assertIn("no_observed_next_in_for_report",no_guard["faults"])
        fixed=audit.audit(norm(raw,N),meta(timestamp_uncertainty_us="0.05"))
        self.assertTrue(fixed["passed"],fixed)
        self.assertEqual(fixed["strict_order_report_count"],N)
        self.assertTrue(fixed["final_guard_observed"])
        self.assertFalse(fixed["final_guard_scored"])
        self.assertFalse(fixed["physical_verified"])
        self.assertFalse(fixed["sensorlock_verified"])
    def test_legacy_false_positive(self):
        raw=corrupted(N)
        self.assertTrue(legacy.inspect(raw,10,"test-port")["passed"])
        z=audit.audit(norm(raw,N,phase=10),meta())
        self.assertFalse(z["passed"])
        self.assertEqual(z["faults"]["ack_crosses_or_ambiguous_at_next_actual_in"],1)
        self.assertEqual(z["strict_order_report_count"],N-1)
    def test_uncertainty_bound_and_ties(self):
        for mode,u in (("cross","0"),("tie","0"),("uncertain","0.03")):
            z=audit.audit(norm(corrupted(3,mode),3,phase=10),meta(timestamp_uncertainty_us=u))
            self.assertEqual(z["faults"]["ack_crosses_or_ambiguous_at_next_actual_in"],1)
            self.assertEqual(z["strict_order_report_count"],2)
        for mode,u in (("ok","0.03"),("uncertain","0.01")):
            z=audit.audit(norm(corrupted(3,mode),3,phase=10),meta(timestamp_uncertainty_us=u))
            self.assertNotIn("ack_crosses_or_ambiguous_at_next_actual_in",z["faults"])
            self.assertEqual(z["strict_order_report_count"],3)
    def test_legacy_corrupted_modes(self):
        expected={"missing":"missing_or_multiple_motion_in","duplicate":"missing_or_multiple_motion_in",
                  "deadline":"ready_deadline_late_or_uncertain",
                  "identity":"target_outside_scored_epochs","no_ack":"missing_ack",
                  "skip":"wrong_token","gap":"capture_gap"}
        # Exact original fixture generator places fault at k=100.
        for mode,field in expected.items():
            z=audit.audit(norm(make(10,mode=mode,n=105),105),meta())
            self.assertFalse(z["passed"])
            self.assertIn(field,{**z["faults"],**z["slips"]},mode)
    def test_ids_and_wrong_epoch(self):
        def changed(f):
            rows=list(norm(make(10,n=4),4))
            for r in rows:f(r)
            return audit.audit(rows,meta())
        def wrong_index(r):
            if r["event"]=="host_in" and r["token_id"]=="1":r["sof_index"]="0"
        self.assertIn("wrong_sof_index",changed(wrong_index)["faults"])
        def wrong_target(r):
            if r["event"]=="ready" and r["report_id"]=="r1":r["expected_token_id"]="0"
        self.assertIn("target_collision",changed(wrong_target)["faults"])
        def wrong_ack(r):
            if r["event"]=="data_ack" and r["report_id"]=="r1":r["token_id"]="0"
        self.assertIn("ack_token_collision",changed(wrong_ack)["faults"])
        def dup_report(r):
            if r["event"]=="data_ack" and r["report_id"]=="r1":r["report_id"]="r0"
        self.assertIn("duplicate_ack_report_id",changed(dup_report)["faults"])
        def dup_token(r):
            if r["event"]=="host_in" and r["token_id"]=="1":r["token_id"]="0"
        self.assertIn("duplicate_token_id",changed(dup_token)["faults"])
        def mixed_clock(r):
            if r["event"]=="host_in" and r["token_id"]=="1":r["clock_id"]="another-clock"
        self.assertIn("clock_id_mismatch",changed(mixed_clock)["faults"])
    def test_in_ambiguous_sof_boundary(self):
        # Legacy phase 0 shares the exact timestamp with SOF; unknown ordering
        # cannot be certified by the new guard.
        z=audit.audit(norm(make(10,phase=0,n=4),4,phase=0),meta())
        self.assertIn("token_sof_boundary_ambiguous",z["faults"])
    def test_wrapped_phase_not_false_stable(self):
        # Alternating phase 1/124 is not stable under an unambiguous SOF association.
        events=make(10,phase=1,n=4)
        for r in events:
            if r.get('token_id') in ('1','3') or r.get('report_id') in ('r1','r3'):
                r['time_us']+=123
        # Late ACK for phase 124 can cross the next SOF but is not a next-IN slip.
        z=audit.audit(norm(sorted(events,key=lambda r:r['time_us']),4,phase=1),meta())
        self.assertIn('unstable_or_uncertain_in_phase',z['faults'])
    def test_metadata(self):
        for m in (meta(clock_basis="independent"),meta(time_unit="ns"),
                  meta(timestamp_semantics={"data_ack":"software_completion"}),
                  meta(all_motion_in_observed=False),
                  meta(timestamp_uncertainty_us="NaN"),meta(timestamp_uncertainty_us="-1"),
                  meta(schema_version=True),meta(trace_kind="physical_guaranteed")):
            with self.assertRaises(audit.AuditError):audit.audit([],m)
        m=meta();del m["timestamp_uncertainty_us"]
        with self.assertRaises(audit.AuditError):audit.audit([],m)
        z=audit.audit(norm(make(10,n=3),3),meta(trace_kind="declared_decoded_bus"))
        self.assertFalse(z["input_provenance_verified"])
        self.assertFalse(z["hardware_latency_verified"])
    def test_cli(self):
        p=Path(__file__).resolve().parent
        c=p/"sample.csv"; m=p/"metadata-example.json"
        out=subprocess.run([sys.executable,"-B",str(Path(audit.__file__).resolve()),str(c),str(m)],capture_output=True,text=True)
        self.assertEqual(out.returncode,1,(out.stdout,out.stderr))
        self.assertEqual(json.loads(out.stdout)["strict_order_report_count"],3)
        out=subprocess.run([sys.executable,"-B",str(Path(audit.__file__).resolve()),str(c),str(c)],capture_output=True,text=True)
        self.assertEqual(out.returncode,2)
        self.assertIn("input_error",out.stderr)
if __name__=="__main__":
    unittest.main()
