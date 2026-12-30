"""Verify catalogue structural integrity and cross-check bounded evidence records."""
from pathlib import Path
import json
p=Path(__file__).resolve().parent
def read(name):return json.loads((p/name).read_text(encoding="utf-8-sig"))
c=read("catalog.json");e=read("native-evidence.json")
fs=c["functions"]
ids={x["id"] for x in fs};addresses={x["entry"] for x in fs}
assert len(ids)==len(addresses)==len(fs)==37
assert all(x["input"] and x["output"] and x["limit"] and set(x["evidence"])<=set(c["coverage_meaning"]) and set(x["calls"])<=ids for x in fs)
assert e["stock_sha256"]==c["stock_sha256"] and not e["physical_tested"] and not e["device_access"]
assert e["native_groups"]==5
assert e["lifecycle"]["actual_registration"] and e["lifecycle"]["class_readiness_callbacks_preserve_pending_ring_and_busy"]
comp=e["completion"];assert [x["injected_class_completion_status"] for x in comp]==[0,-5,-1]
assert len({tuple(x["ordinary_callback_args"]) for x in comp})==1
assert all(x["retired_head"] and not x["physical_delivery_known"] for x in comp)
a=e["alternate"];assert a["ordinary_drop_counter_increment"]==1 and a["rate128_callback_dropped_remaining_alternate_count"]==15
assert a["direct_completion_did_not_pop_ring2"] and a["native_rate_code_divisors"]["128"]==0
print("PASS: 37 unique ordinary catalogue entries, 5 bounded native groups, evidence scope and call references consistent")
