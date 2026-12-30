"""Strict companion to the existing R39 read-only Auto T_IN checker; no device I/O."""
from collections import Counter
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec
_BASE = Path(__file__).resolve().parents[1] / "R39-AUTOTIN-OFFLINE-LAB" / "autotin.py"
_spec = spec_from_file_location("orcus_r39_autotin", _BASE)
_v = module_from_spec(_spec)
_spec.loader.exec_module(_v)

def inspect(rows, margin, port, model_only=True):
    """A decoded ACK must still belong to the most recently observed motion IN.
    Equal timestamp at the transaction boundary is ambiguous and fails closed.
    This adds negative evidence only; it cannot establish a physical trace."""
    bad = Counter()
    def observed():
        current, last_ack = None, None
        for row in rows:
            if row.get("endpoint") == "motion":
                kind = row.get("event")
                t = float(row["time_us"])
                if kind == "host_in":
                    if last_ack is not None and last_ack >= t:
                        bad["ambiguous_ack_at_next_motion_in"] += 1
                    current, last_ack = row.get("token_id"), None
                elif kind == "data_ack" and current is not None:
                    if current != row.get("token_id"):
                        bad["ack_not_for_current_motion_in"] += 1
                    else:
                        last_ack = t
            yield row
    out = _v.inspect(observed(), margin, port, model_only)
    if bad:
        out["faults"].update(bad)
        out["passed"] = False
        out["zero_slip_95_upper_iid"] = None
    return out
