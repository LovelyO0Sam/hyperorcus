"""Pure wired Frame Sync transaction supervisor. Research only; no device backend.
Time is a monotonic EXTENDED integer timer tick, not raw wraparound timestamps.
Each SPI launch consumes a grant from a hypothetical verified board arbiter.
No GPIO, USB, RF, register address, control packet or flash code is present.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Proof:
    frame_actuator: bool = False
    independent_frame_counter: bool = False
    spi_bus_and_cs: bool = False
    bounded_transfer_costs: bool = False
    bounded_factory_restore: bool = False
    def complete(self):
        return all(v is True for v in vars(self).values())

ORCUS_W15 = Proof()  # distinct hardware acceptance gates, not user-set preferences

@dataclass(frozen=True)
class Budget:
    # Offsets/bounds require *measured* units in production; tests use synthetic ticks.
    period:int; rise:int; fall:int; read:int; write_max:int; read_max:int
    cs_rearm:int; publish:int; reserve:int; dispatch_jitter:int; stall_limit:int; restore_max:int
    def __post_init__(self):
        if any(type(i) is not int or i < 0 for i in vars(self).values()):
            raise ValueError("all budgets must be nonnegative integer ticks")
        if min(self.write_max,self.read_max,self.stall_limit,self.period,self.restore_max)<=0:
            raise ValueError("zero-duration transaction or watchdog")
        if not (self.rise+self.dispatch_jitter+self.write_max+self.cs_rearm <= self.fall and
                self.fall+self.dispatch_jitter+self.write_max+self.cs_rearm <= self.read and
                self.read+self.dispatch_jitter+self.read_max+self.publish+self.reserve < self.period):
            raise ValueError("timeline does not fit")

class WiredShadow:
    """Caller must report all SOFs, grant changes, completions, and timer deadlines.
    Does not publish motion; existing button/wheel and motion dispatch stay independent.
    """
    names=('rise','fall','read')
    def __init__(self, budget):
        self.b=budget; self.epoch=0; self.seq=0; self.state='native'
        self.last_reason=None; self.last_t=None; self.active=None; self.t0=None
        self.idle_since=None; self.last_frame=None; self.equal=0
        self.samples=self.stops=self.stale=0; self.recovery_deadline=None; self.restore_asked=False
    def enable(self,proof,*,wired,awake,exclusive,now):
        if type(now) is not int or now < 0 or self.state!='native' or not wired or not awake or not exclusive or not proof.complete():
            return False
        self.epoch+=1; self.state='await_sof'; self.active=None; self.t0=None
        self.idle_since=self.last_frame=None; self.last_t=self.enabled_at=now; self.equal=0
        self.last_reason=None
        return True
    def stop(self,reason):
        if self.state in ('native','drain','lockout'): return
        self.recovery_deadline=(self.last_t if self.last_t is not None else 0)+self.b.restore_max
        self.restore_asked=False; self.state='drain'; self.stops+=1; self.last_reason=reason
        # No further control requests. Do NOT synthesize END or force busy -> free.
    def recover(self,t,*,bus_quiescent,factory_restored=False):
        if self.state!='drain': return
        if type(t) is not int or t<(self.last_t or 0) or t>self.recovery_deadline:
            self.state='lockout'; return 'manual recovery required'
        self.last_t=t
        if not bus_quiescent: return
        if not self.restore_asked:
            self.restore_asked=True; return 'request verified factory restore'
        if factory_restored:
            self.state='native'; self.active=None; self.epoch+=1
            return 'native confirmed'
    def _clock(self,t):
        if type(t) is not int or t<0 or (self.last_t is not None and t<self.last_t):
            self.stop('clock discontinuity'); return False
        self.last_t=t; return True
    def sof(self,t,*,wired=True,awake=True,clock_valid=True):
        if self.state in ('native','drain','lockout'): return False
        if not self._clock(t): return False
        if not (wired and awake and clock_valid): self.stop('lost wired clock'); return False
        if self.state!='await_sof' or (self.t0 is None and t>self.enabled_at+self.b.period) or (self.t0 is not None and t-self.t0!=self.b.period):
            self.stop('missing, duplicate or unfinished SOF'); return False
        self.seq+=1; self.t0=t; self.state='rise'
        return True
    def poll(self,t,*,bus_granted=True):
        if self.state in ('native','drain','lockout') or not self._clock(t): return
        if self.active is not None:
            if not bus_granted: self.stop('lost bus grant')
            elif t>self.active[2]: self.stop('SPI completion timeout')
            return
        if self.state=='await_sof':
            if t>(self.t0 if self.t0 is not None else self.enabled_at)+self.b.period: self.stop('SOF timeout')
            return
        slot=self.t0+getattr(self.b,self.state)
        if t<slot: return
        if t>slot+self.b.dispatch_jitter: self.stop('missed scheduling window'); return
        if not bus_granted or (self.idle_since is not None and t-self.idle_since<self.b.cs_rearm):
            self.stop('bus ownership/timing'); return
        token=(self.epoch,self.seq,self.state)
        self.active=(token,t,t+(self.b.read_max if self.state=='read' else self.b.write_max))
        return token
    def end(self,token,t,*,ok=True,independent_frame=None):
        if self.state in ('native','drain','lockout') or self.active is None or token!=self.active[0]:
            self.stale+=1; return False
        if not self._clock(t): return False
        if not ok or not (self.active[1]<t<=self.active[2]):
            self.stop('invalid SPI END'); return False
        self.active=None; self.idle_since=t
        if self.state=='rise': self.state='fall'; return True
        if self.state=='fall': self.state='read'; return True
        # Only a board-proven continuously advancing exposure ID is valid here.
        # Equal/zero DX/DY, P0.08, SPI-start counter and status B7/BF are not IDs.
        if type(independent_frame) is not int or not 0<=independent_frame<=0xffff:
            self.stop('missing independent frame'); return False
        if self.last_frame is not None:
            delta=(independent_frame-self.last_frame)&0xffff
            if delta>=0x8000: self.stop('ambiguous frame order'); return False
            if delta>1: self.stop('skipped exposure frame'); return False
            self.equal=self.equal+1 if delta==0 else 0
            if self.equal>=self.b.stall_limit:
                self.stop('frame stalled'); return False
        self.last_frame=independent_frame; self.samples+=1; self.state='await_sof'
        return True
