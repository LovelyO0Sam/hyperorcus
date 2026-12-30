"""Injected condition matrix, no actual device or actuator present."""
import unittest
from dataclasses import replace
from itertools import product
from feedback_contract import Gate,Scope,Qualification,Observation,CleanProof,K

def qualification(epoch=1,**kwargs):
    q=Qualification(
        Scope(epoch,"synthetic mouse","synthetic firmware","active-test",
              "injected shared clock","synthetic calibration","injected exposure map"),
        independent_mapping=True,one_pulse_per_exposure=True,same_calibrated_clock=True,
        count_coverage_proved=True,independent_frame_id=True,actual_sof_id=True,
        independent_target=True,prior_long_capture_admissible=True,valid_until=100_000_000,
        hypothetical_transaction_contract=True)
    return replace(q,**kwargs)

def observation(q,i,**kwargs):
    start=(i+1)*q.period_ns
    o=Observation(q.scope,i,start,start+q.period_ns,i+100,
                  start+q.target_ns,1)
    return replace(o,**kwargs)

def deliver(g,o,delay=100):
    return g.observe(o,o.sof_end+delay)

def armed(q=None):
    q=q or qualification()
    g=Gate();assert g.arm(q,0)
    return g,q

def stable(g,q,start=0,**kwargs):
    for i in range(start,start+K):
        o=observation(q,i,**kwargs);assert deliver(g,o),(i,g.report(g.now))
        if i<start+K-1:assert not g.report(g.now)["current_synthetic_feedback_qualified"]
    assert g.report(g.now)["current_synthetic_feedback_qualified"]
    return g

def reserved(q=None):
    g,q=armed(q);stable(g,q)
    token=g.reserve(g.now)
    assert token is not None
    return g,q,token

def committed():
    g,q,t=reserved();assert g.commit(t,g.now+100)
    return g,q,t

def proof(t,at,**kwargs):
    return replace(CleanProof(t,at,independent=True,unchanged_or_restored_original=True,
                              outstanding_effect_absent=True),**kwargs)

class ModelChecks(unittest.TestCase):
    def no_physical(self,g):
        r=g.report(g.now)
        for k in ("sensorlock_verified","frame_sync_verified","orcus_hardware_verified",
                  "physical_latency_measured","actuator_supported"):self.assertFalse(r[k])
        self.assertEqual(r["physical_commands_emitted"],0)
    def test_complete_consecutive_synthetic(self):
        g,q=armed()
        stable(g,q)
        self.assertEqual(g.streak,K)
        self.no_physical(g)
    def test_all_qualification_boolean_combinations(self):
        fields=("synthetic_only","independent_mapping","one_pulse_per_exposure",
                "same_calibrated_clock","count_coverage_proved","independent_frame_id",
                "actual_sof_id","independent_target","prior_long_capture_admissible")
        for bits in product((False,True),repeat=len(fields)):
            g=Gate()
            q=qualification(**dict(zip(fields,bits)))
            self.assertEqual(g.arm(q,0),all(bits))
            self.assertFalse(g.report(0)["current_synthetic_feedback_qualified"])
            self.no_physical(g)
    def test_reject_mapped_wrong_source(self):
        for src in ("MOTION","SPI_END","host_timestamp","unknown","actual_optical_unvalidated"):
            g=Gate();self.assertFalse(g.arm(qualification(source=src),0));self.no_physical(g)
    def test_qualification_scope_bounds(self):
        q=qualification()
        for x in (replace(q,valid_until=0),replace(q,uncertainty_ns=501),
                  replace(q,usb_source="host_qpc"),replace(q,scope=replace(q.scope,epoch=0)),
                  replace(q,scope=replace(q.scope,clock="")),replace(q,target_ns=0)):
            g=Gate();self.assertFalse(g.arm(x,0))
    def test_observation_predicate_matrix(self):
        fields=("coverage_complete","independent_count","independent_frame_id","actual_sof_id","coherent")
        for bits in product((False,True),repeat=len(fields)):
            for count in (0,1,2,3):
                g,q=armed();o=observation(q,0,count=count,**dict(zip(fields,bits)))
                self.assertEqual(deliver(g,o),count==1 and all(bits))
                self.assertFalse(g.report(g.now)["current_synthetic_feedback_qualified"])
                self.no_physical(g)
    def test_alias_20k_and_16k(self):
        # 20k@8k alternates 2/3 pulses, 16k@8k 2 each. A last-marker
        # latch or report-ID-derived fake frame id must not pass.
        for counts in ((2,3),(2,)):
            g,q=armed()
            for i in range(32):
                self.assertFalse(deliver(g,observation(q,i,count=counts[i%len(counts)])))
            self.assertFalse(g.report(g.now)["current_synthetic_feedback_qualified"])
            self.assertIsNone(g.reserve(g.now))
        g,q=armed()
        for i in range(32):
            self.assertFalse(deliver(g,observation(q,i,count=1,coverage_complete=False)))
    def test_no_count_pulse_idle_not_stall_proof(self):
        g,q=armed();stable(g,q)
        self.assertFalse(deliver(g,observation(q,K,count=0,frame_id=None,edge=None,motion_state="stationary")))
        self.assertFalse(g.report(g.now)["current_synthetic_feedback_qualified"])
        self.assertEqual(g.state,"hold")
        stable(g,q,K+1,motion_state="stationary")
        self.no_physical(g)
    def test_drop_callback_expires_independent_of_observe(self):
        g,q=armed();stable(g,q);deadline=g.feedback_deadline
        self.assertTrue(g.report(deadline-1)["current_synthetic_feedback_qualified"])
        self.assertFalse(g.report(deadline)["current_synthetic_feedback_qualified"])
        self.assertEqual(g.streak,0)
        # Resume only through K real, consecutive injected frames.
        stable(g,q,K+1)
    def test_expired_qualification_invalidates_even_without_callback(self):
        g,q=armed();stable(g,q)
        self.assertFalse(g.report(q.valid_until)["current_synthetic_feedback_qualified"])
        self.assertEqual(g.state,"unarmed")
        self.assertFalse(g.arm(q,g.now))
    def test_clock_rollback_fails_closed(self):
        g,q=armed();stable(g,q)
        self.assertFalse(g.report(g.now-1)["current_synthetic_feedback_qualified"])
        self.assertEqual(g.state,"unarmed")
    def test_stale_future_deliveries_and_uncertainty(self):
        for delay in (-1,5000,5001,125000):
            g,q=armed();o=observation(q,0)
            self.assertFalse(deliver(g,o,delay))
        for u in (201,500,-1):
            g,q=armed();self.assertFalse(deliver(g,observation(q,0,extra_uncertainty_ns=u)))
    def test_ambiguous_edges(self):
        for delta in (-1,0,299,300,124700,125000,125001):
            g,q=armed();o=observation(q,0)
            self.assertFalse(deliver(g,replace(o,edge=o.sof_start+delta)))
    def test_actual_sof_gap_reorder(self):
        for span in (0,124000-2000,127501,250000):
            g,q=armed();o=observation(q,0)
            self.assertFalse(deliver(g,replace(o,sof_end=o.sof_start+span)))
    def test_small_real_period_variation_contiguous(self):
        g,q=armed();start=125000
        for i in range(K):
            span=125000+(2000 if i%2 else -2000)
            target=(q.target_ns*span+q.period_ns//2)//q.period_ns
            o=Observation(q.scope,i,start,start+span,i+100,start+target,1)
            self.assertTrue(deliver(g,o));start+=span
        self.assertTrue(g.report(g.now)["current_synthetic_feedback_qualified"])
    def test_slot_frame_and_absolute_epoch_slips(self):
        for d,kind in ((1,"frame skip"),(-1,"frame backward"),(0,"duplicate frame")):
            g,q=armed();stable(g,q);o=observation(q,K)
            fid=o.frame_id+d if d else o.frame_id-1
            self.assertFalse(deliver(g,replace(o,frame_id=fid)))
            self.assertFalse(g.report(g.now)["current_synthetic_feedback_qualified"])
        g,q=armed();stable(g,q)
        self.assertTrue(deliver(g,observation(q,K+1))) # deadline already expired; new streak starts
        self.assertEqual(g.streak,1)
        self.assertFalse(g.report(g.now)["current_synthetic_feedback_qualified"])
        g,q=armed();stable(g,q)
        # Absolute timestamps cannot be repeated even if a synthetic ID advances.
        prior=g.last
        self.assertFalse(g.observe(replace(prior,slot=prior.slot+1,frame_id=prior.frame_id+1),g.now))
        self.assertFalse(g.report(g.now)["current_synthetic_feedback_qualified"])
    def test_logical_slot_skip_in_next_sof(self):
        g,q=armed();stable(g,q)
        self.assertFalse(deliver(g,observation(q,K,slot=K+1)))
        self.assertFalse(g.report(g.now)["current_synthetic_feedback_qualified"])
    def test_prequalification_interval_rejected_even_with_fresh_delivery(self):
        q=qualification();g=Gate();o=observation(q,0)
        self.assertTrue(g.arm(q,o.sof_start+100))
        self.assertFalse(deliver(g,o))
        stable(g,q,1)
    def test_post_ack_partial_interval_cannot_vote(self):
        g,q,t=committed();now=g.now+100
        self.assertTrue(g.ack(t,now,proof(t,now)))
        self.assertFalse(deliver(g,observation(q,K)))
        stable(g,q,K+1)
    def test_same_slot_after_reject_cannot_replay(self):
        g,q=armed();o=observation(q,0)
        self.assertFalse(deliver(g,replace(o,count=2)))
        self.assertFalse(g.observe(o,g.now))
        self.assertFalse(g.report(g.now)["current_synthetic_feedback_qualified"])
    def test_frame_id_rollover_without_new_epoch(self):
        g,q=armed();o=observation(q,0,frame_id=(1<<63)-1)
        self.assertTrue(deliver(g,o))
        self.assertFalse(deliver(g,observation(q,1,frame_id=0)))
    def test_out_of_phase_and_drift_do_not_qualify(self):
        g,q=armed()
        for i in range(K*2):
            o=observation(q,i)
            self.assertTrue(deliver(g,replace(o,edge=o.edge+5000+i*100)))
        self.assertFalse(g.report(g.now)["current_synthetic_feedback_qualified"])
        self.assertEqual(g.valid_streak,K)
        self.assertIsNone(g.reserve(g.now))
    def test_scope_mismatch_requires_new_epoch(self):
        for field,value in (("device","other"),("firmware","other"),("mapping","other"),
                            ("clock","other"),("calibration","other"),("operating_mode","idle")):
            g,q=armed();stable(g,q)
            self.assertFalse(deliver(g,observation(q,K,scope=replace(q.scope,**{field:value}))))
            self.assertEqual(g.state,"unarmed")
            self.assertFalse(g.arm(q,g.now))
            q2=qualification(2,scope=replace(q.scope,epoch=2,**{field:value}))
            self.assertTrue(g.arm(q2,g.now))
            stable(g,q2,K+2)
    def test_scope_change_without_observation(self):
        g,q=armed();stable(g,q);g.transition(g.now,"mode changed")
        self.assertEqual(g.state,"unarmed")
        self.assertFalse(g.report(g.now)["current_synthetic_feedback_qualified"])
    def test_no_hypothetical_contract_no_token(self):
        for capability in (False,"truthy but not explicit"):
            g,q=armed(qualification(hypothetical_transaction_contract=capability));stable(g,q)
            self.assertIsNone(g.reserve(g.now))
            self.no_physical(g)
    def test_cancel_uncommitted_no_debt(self):
        g,q,t=reserved();self.assertFalse(g.report(g.now)["current_synthetic_feedback_qualified"])
        self.assertTrue(g.cancel(t,g.now+1))
        self.assertFalse(g.debt)
        self.assertFalse(g.commit(t,g.now+2))
        stable(g,q,K)
    def test_reservation_timeout_and_transition(self):
        g,q,t=reserved()
        self.assertFalse(g.commit(t,t.deadline_ns))
        self.assertFalse(g.debt);self.assertIsNone(g.token)
        g,q,t=reserved();g.transition(g.now+1)
        self.assertFalse(g.debt);self.assertIsNone(g.token)
        self.assertTrue(g.arm(qualification(2),g.now))
    def test_new_observation_invalidates_uncommitted_token(self):
        g,q,t=reserved();self.assertTrue(g.now<t.deadline_ns)
        # Extra observation in same synthetic time interval is inconsistent;
        # reservation cannot survive.
        self.assertFalse(g.observe(observation(q,K),g.now+10))
        self.assertFalse(g.commit(t,g.now+1));self.assertFalse(g.debt)
    def test_commit_ack_clean_new_streak(self):
        g,q,t=committed()
        now=g.now+100
        self.assertTrue(g.ack(t,now,proof(t,now)))
        self.assertFalse(g.debt)
        self.assertFalse(g.report(now)["current_synthetic_feedback_qualified"])
        self.assertFalse(g.ack(t,now+1,proof(t,now+1)))
        stable(g,q,K+1)
        next_token=g.reserve(g.now);self.assertGreater(next_token.id,t.id)
    def test_duplicate_commit_and_cancel_do_not_clear_debt(self):
        g,q,t=committed()
        self.assertFalse(g.commit(t,g.now+1))
        self.assertFalse(g.cancel(t,g.now+1))
        self.assertTrue(g.debt)
        self.assertIsNone(g.reserve(g.now))
    def test_plain_ack_never_proves_clean(self):
        g,q,t=committed()
        self.assertFalse(g.ack(t,g.now+1))
        self.assertTrue(g.debt);self.assertEqual(g.state,"quarantine")
    def test_all_clean_proof_boolean_combinations(self):
        fields=("independent","unchanged_or_restored_original","outstanding_effect_absent")
        for bits in product((False,True),repeat=3):
            g,q,t=committed();now=g.now+1
            ok=g.ack(t,now,proof(t,now,**dict(zip(fields,bits))))
            self.assertEqual(ok,all(bits))
            self.assertEqual(g.debt,not all(bits))
            self.no_physical(g)
    def test_precommit_or_same_time_clean_proof(self):
        for dt in (-1,0):
            g,q,t=committed()
            self.assertFalse(g.ack(t,g.now+1,proof(t,g.committed_ns+dt)))
            self.assertTrue(g.debt)
    def test_undo_unknown_effect_requires_matching_postquarantine_proof(self):
        g,q,t=committed()
        g.transition(g.now+1)
        self.assertEqual(g.state,"quarantine")
        self.assertTrue(g.debt)
        self.assertFalse(g.arm(qualification(2),g.now))
        self.assertFalse(g.ack(t,g.now+1,proof(t,g.now+1)))
        now=g.now+1
        self.assertFalse(g.recovery(proof(replace(t,id=t.id+1),now),now))
        self.assertFalse(g.recovery(proof(t,g.quarantine_ns),now))
        self.assertFalse(g.recovery(proof(t,now,outstanding_effect_absent=False),now))
        self.assertTrue(g.recovery(proof(t,now),now))
        self.assertFalse(g.debt)
        self.assertFalse(g.arm(q,g.now))
        q2=qualification(2);self.assertTrue(g.arm(q2,g.now));stable(g,q2,K+1)
    def test_timeout_without_callbacks_must_quarantine(self):
        g,q,t=committed()
        self.assertFalse(g.report(t.deadline_ns)["current_synthetic_feedback_qualified"])
        self.assertTrue(g.debt);self.assertEqual(g.state,"quarantine")
        self.assertIsNone(g.reserve(g.now))
        self.assertFalse(g.ack(t,g.now+1,proof(t,g.now+1)))
        self.assertTrue(g.recovery(proof(t,g.now+1),g.now+1))
    def test_recovery_clock_rollback_cannot_retire(self):
        g,q,t=committed();g.transition(g.now+100)
        old=g.now;self.assertFalse(g.recovery(proof(t,old-1),old-1))
        self.assertTrue(g.debt)
    def test_stale_ack_does_not_clear_live_transaction(self):
        g,q,t=committed();wrong=replace(t,id=0)
        self.assertFalse(g.ack(wrong,g.now+1,proof(wrong,g.now+1)))
        self.assertEqual(g.transaction_state,"inflight")
        self.assertTrue(g.debt)
    def test_model_never_physical_even_success(self):
        g,q,t=committed();now=g.now+100
        self.assertTrue(g.ack(t,now,proof(t,now)))
        stable(g,q,K+1)
        self.no_physical(g)

if __name__=="__main__":
    unittest.main(verbosity=2)



