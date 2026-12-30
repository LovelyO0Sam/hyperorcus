"""Ordinary single-order rate transition reference, not deployable firmware.

Reuse existing bounded source ownership, deferred admission, and completion
token model. No USB device, firmware, timing source, or driver calls.
"""
from hashlib import sha256
from pathlib import Path
from importlib.util import module_from_spec, spec_from_file_location
import sys

# Keep the sibling source read-only even when this module is imported normally.
sys.dont_write_bytecode=True

_BASE=Path(__file__).resolve().parents[1]/"ORDINARY-REPORT-LAB"/"owner_contract.py"
_PIN="4a1b42315c5915c88ff903d52527f4a74f86ec0662f9423c82d5fe4af100e3bc"
if sha256(_BASE.read_bytes()).hexdigest()!=_PIN:
    raise RuntimeError("Ordinary source-owner reference no longer matches the audited version")
_SPEC=spec_from_file_location("_orcus_ordinary_owner_ref",_BASE)
_MOD=module_from_spec(_SPEC)
sys.modules[_SPEC.name]=_MOD
_SPEC.loader.exec_module(_MOD)
OrderedOwner=_MOD.OrderedOwner
Report=_MOD.Report

# Ordinary lower-rate software divider. 8K uses qualified direct-ready events,
# not the alternate low-rate tick path; zero is a route selector, not no service.
DIVISORS={1000:8,2000:4,4000:2,8000:0}

class RateTransition:
    """One chronological ordinary queue; change scheduling, not ownership.

    Caller supplies only already accepted ordinary source records and explicitly
    qualified software slot/direct service events. An event carries transport
    epoch, rate generation and unique increasing serial, all logical contract
    values (not identified stock firmware fields).
    """
    def __init__(self,hz=8000,capacity=25):
        self._check_rate(hz)
        self.owner=OrderedOwner(capacity)
        self.rate_hz=hz
        self.rate_generation=1
        self.tick=0
        self.last_service_serial=-1
    @staticmethod
    def _check_rate(hz):
        if type(hz) is not int or hz not in DIVISORS:
            raise ValueError("recognized ordinary rate only")
    @property
    def transport_epoch(self):
        return self.owner.epoch
    @property
    def service_divider(self):
        return DIVISORS[self.rate_hz]
    @property
    def service_kind(self):
        return "qualified_direct_ready" if self.service_divider==0 else "qualified_software_slot"
    def _reset_rate_phase(self):
        self.rate_generation+=1
        self.tick=0
        self.last_service_serial=-1
    def change_rate(self,hz):
        """Logical atomic rate change. No source/queue/descriptor is reset.

        Duplicate/idempotent effective rate selection does not rephase. A
        genuinely new effective rate starts new cadence from zero; no old
        partial ticks or credit migrate. In-flight tokens remain valid in the
        same transport epoch regardless of new scheduling generation.
        """
        self._check_rate(hz)
        if hz==self.rate_hz:
            return False
        self.rate_hz=hz
        self._reset_rate_phase()
        return True
    def offer(self,p):
        """Source ownership follows the existing bounded FIFO contract."""
        return self.owner.offer(p)
    def service_event(self,*,kind,transport_epoch,rate_generation,serial,ready):
        """At most one attempt at a distinct, current, qualified service event.

        Invalid/stale event is not counted. Lower rates count actual supplied
        software slots, never infer extra elapsed slots. Once due, the service
        opportunity is consumed even if empty, unready, busy or quarantined:
        no backlog of timing credit or catch-up burst. 8K uses a direct wake;
        the actual endpoint/source qualification must be independently proved.
        """
        if (transport_epoch!=self.transport_epoch or rate_generation!=self.rate_generation
                or kind!=self.service_kind or type(serial) is not int
                or serial<0 or serial<=self.last_service_serial):
            return None
        if type(ready) is not bool:
            raise ValueError("ready must be an explicitly qualified ordinary event boolean")
        self.last_service_serial=serial
        div=self.service_divider
        if div:
            self.tick+=1
            if self.tick<div:
                return None
            self.tick=0
        if not ready:
            return None
        return self.owner.service(self.transport_epoch)
    def submission_result(self,token,outcome):
        """Only use semantic outcomes supported by the actual send contract.

        An unknown submission is neither accepted nor a pre-accept refusal.
        Preserve its pending ownership and quarantine, without fabricating
        acceptance or making another attempt.
        """
        if outcome not in ("accepted","definitely_not_accepted","unknown"):
            raise ValueError("semantic submission outcome required")
        if self.owner.inflight!=(token,False):
            return "STALE_OR_INVALID"
        if self.owner.quarantined:
            return "NEEDS_LIFECYCLE_RESOLUTION"
        if outcome=="unknown":
            self.owner.quarantined=True
            return "NEEDS_LIFECYCLE_RESOLUTION"
        return self.owner.submit_result(token,outcome=="accepted")
    def completion(self,token,outcome):
        """No numeric driver status or guessed delivery classification."""
        if outcome not in ("delivered","not_delivered","unknown"):
            raise ValueError("semantic completion outcome required")
        if self.owner.quarantined and self.owner.inflight and self.owner.inflight[0]==token:
            return "NEEDS_LIFECYCLE_RESOLUTION"
        return self.owner.complete(token,outcome)
    def reset_transport_epoch(self):
        """Only at independently established normal transport lifecycle boundary.

        This is deliberately separate from change_rate. Reports/uncertainty
        explicitly reported as abandoned by the existing contract are not
        silently counted as delivered.
        """
        result=self.owner.reset_transport_epoch()
        self._reset_rate_phase()
        return result
