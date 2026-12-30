"""Validate saved ordinary lifecycle evidence; no device or file writes."""
from pathlib import Path
import json
p=Path(__file__).resolve().parent
e=json.loads((p/"native-evidence.json").read_text(encoding="utf-8-sig"))
assert e["stock_sha256"]=="3c78ed550e27544dda29ad9ac573768f2088fd6fc899fa7114a72496266bf4d3"
assert e["model_only"] and not e["physical_tested"] and not e["device_access"]
c={x["name"]:x for x in e["cases"]}
assert set(c)=={"pause_resume_like","stack_remove_ready_config_like","reset_config_like","duplicate_pause_then_resume_like"}
for row in c.values():
 assert row["pending_ring_byte_identical"] and row["no_new_offers_during_events"]
 seq=[x["event_code"] for x in row["events"]]
 assert seq==row["event_queue"]["queued_codes"]
 assert row["event_queue"]["nodes_allocated"]==row["event_queue"]["nodes_released"]==len(seq)
assert [x["mode"] for x in c["pause_resume_like"]["events"]]==[3,2]
assert [x["motion_busy"] for x in c["pause_resume_like"]["events"]]==[0,0]
assert [x["mode"] for x in c["stack_remove_ready_config_like"]["events"]]==[0,1,2]
assert [x["motion_busy"] for x in c["stack_remove_ready_config_like"]["events"]]==[1,1,0]
assert [x["motion_busy"] for x in c["reset_config_like"]["events"]]==[1,0]
d=c["duplicate_pause_then_resume_like"]["events"]
assert [x["mode"] for x in d]==[3,3,3] and [x["saved_mode"] for x in d]==[2,3,3]
assert d[-1]["gate"]==1
assert [x["motion_busy"] for x in e["no_ready_control"]["events"]]==[1,0]
late=e["delayed_completion"]
assert late["ring_head_retained_after_old_completion"] and late["explicit_later_worker_offers_same_payload_twice_in_fixture"]
assert not late["physical_duplicate_or_old_completion_reachability_proven"]
nodes=sum(x["event_queue"]["nodes_released"] for x in c.values())+e["no_ready_control"]["event_queue"]["nodes_released"]+late["event_queue"]["nodes_released"]
assert nodes==14
print("PASS: six bounded ordinary lifecycle groups, 14 software-event nodes allocated/dispatched/released; no device or physical result claim")
