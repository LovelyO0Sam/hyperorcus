"""W153 reference-only SOF ordinary report retry prerequisites.
Not firmware. Read-only logical decision helper. The real current image does
NOT provide a verified failure episode/epoch or descriptor-to-head identity.
No register/resource access. No synchronization implementation here.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Snapshot:
    has_report: bool
    busy: bool
    driver_thread: bool
    wired_ready: bool
    source_waiter: bool
    driver_ready: bool
    driver_software_empty: bool
    verified_failure_epoch: bool

def eligible(s):
    # No extra submit/mutex/allocation when normal source has no work/busy.
    if not s.has_report:return "empty"
    if s.busy:return "busy"
    if not s.driver_thread:return "context"
    if not s.wired_ready:return "mode"
    if not s.source_waiter:return "owner_active"
    if not s.driver_ready:return "driver_not_ready"
    if not s.driver_software_empty:return "descriptor_or_completion"
    if not s.verified_failure_epoch:return "identity_epoch_unknown"
    return "would_try_once"

# In a proved same-epoch fixture only:
# 1. Existing physical-device-independent controller mutex try_lock(NO_WAIT).
# 2. Refuse on contention, recheck all gates under same cooperative context.
# 3. At most one original FIRST call per software SOF; original inner
#    recursive mutex is acquired by native driver, released by native driver.
# 4. Outer mutex release, no wait/spin/new owner token, no direct queue pop.
#
# The original live failure epoch/descriptor ownership and full allocation/
# stack/context bound are not established. This is not a deployable patch.

