"""Check recorded normalized-rate results; standard library, no device or writes."""
from pathlib import Path
import json
d=json.loads((Path(__file__).resolve().parent/"native-evidence.json").read_text(encoding="utf-8-sig"))
assert d["stock_sha256"]=="3c78ed550e27544dda29ad9ac573768f2088fd6fc899fa7114a72496266bf4d3"
assert d["model_only"] and not d["physical_tested"] and not d["device_access"]
assert len(d["normalized_boundary_static"])==2 and all(x["caller_or_payload_unexamined"] for x in d["normalized_boundary_static"])
m={x["code"]:x for x in d["rate_matrix"]};assert set(m)=={1,16,32,64,128}
assert all(x["ordinary_alternate_route"]==(k!=128) and x["known_queue_tick_busy_buffer_unchanged"] for k,x in m.items())
assert [m[k]["ordinary_service_divisor"] for k in (1,16,32,64,128)]==[8,8,4,2,0]
assert [m[k]["existing_config_divider"] for k in (1,16,32,64,128)]==[8,8,4,2,1]
rows=d["transitions"];assert len(rows)==5
assert rows[0]["accepted_order"]==["A","B","C"]
assert rows[1]["chronological_source_order"]==["A","C"] and rows[1]["accepted_order"]==["C","A"]
assert rows[1]["final_button"]==1 and rows[1]["expected_final_button"]==0 and not rows[1]["physical_reachability_proven"]
assert rows[2]["older_alternate_reports_still_pending"]==2 and rows[2]["accepted_order"]==["C"]
assert [x["new_ticks_until_first_accepted"] for x in rows[3:]]==[7,1]
assert all(a["known_queue_tick_busy_buffer_unchanged"] for r in rows for a in r["apply"])
print("PASS: 5 legal setting rows + 5 ordinary transition scenarios; static post-normalization boundaries and all evidence constraints verified")
