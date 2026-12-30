"""Independent V3-style single-pulse phase controller, offline contract.
The physical source must be separately proved. No MMIO, device IO or register writes.
All numbers in tests are illustrative; this is not an ORCUS optical measurement.
"""
from dataclasses import dataclass
from itertools import product
from math import ceil

MOD=2**52
INVALID=127

def error(age,period,target):
    if not (0<=age<125 and 35<=period<=120 and 0<=target<period):
        return INVALID
    e=age%period-target
    half=period//2
    if e>half:e-=period
    if e< -half:e+=period
    return e

@dataclass
class DPLL:
    nominal:int=25
    period:int=94
    target:int=18
    deadband:int=5
    cooldown:int=0
    epoch:int=1
    last_edge:int|None=None
    accumulator:int=0
    direction:int=0
    streak:int=0
    debt:bool=False
    dirty:bool=False
    quiet:int=0
    phase_proved:bool=False
    awaiting:int=0
    def __post_init__(self):
        assert 1<=self.nominal<255 and 35<=self.period<=120 and 0<=self.target<self.period and 0<self.deadband<=self.period//2
    def vote(self,*,edge,reference,epoch,single,coherent,owns,rf_correction=False):
        # Mandatory restore is independent of feedback/cooldown; lifecycle still
        # requires the same transport and successful actual register snapshot.
        if self.dirty or not owns:return 'restore_original' if self.debt or self.dirty else 'off'
        if self.debt:return self.nominal
        cooling=self.cooldown>0
        if cooling:self.cooldown-=1
        if not (self.phase_proved and single and coherent and epoch==self.epoch and edge is not None and reference is not None):
            self.quiet+=1;self.accumulator=self.streak=self.direction=0
            return None
        if self.last_edge is not None:
            dt=(edge-self.last_edge)%MOD
            if dt==0 or dt>=MOD//2:
                self.quiet+=1;self.accumulator=self.streak=self.direction=0
                return None
        age=(reference-edge)%MOD
        e=error(age,self.period,self.target)
        if e==INVALID:
            self.accumulator=self.streak=self.direction=0
            return None
        self.last_edge=edge;self.quiet=0
        if abs(e)<=self.deadband or rf_correction or cooling or self.awaiting:
            self.accumulator=self.streak=self.direction=0
            return None
        d=1 if e>0 else -1
        if d!=self.direction:self.accumulator=self.streak=0;self.direction=d
        self.streak=min(8,self.streak+1)
        self.accumulator=max(-240,min(240,self.accumulator+e))
        if self.streak>=3 and abs(self.accumulator)>=2*self.deadband:
            self.awaiting=self.nominal+d
            return self.awaiting
        return None
    def finish(self,u,*,write_ok,gate_ok,readback_ok):
        # Unknown completion is never interpreted as U nominal. Require the
        # captured original configuration, not a guessed nominal register.
        if not (write_ok and gate_ok and readback_ok):
            self.dirty=True;self.debt=True;self.awaiting=0
            return 'restore_original'
        if self.debt:
            assert u==self.nominal
            self.debt=False;self.awaiting=0;self.cooldown=24
        else:
            assert self.awaiting==u and u in (self.nominal-1,self.nominal+1)
            self.debt=True;self.awaiting=0
        self.accumulator=self.streak=self.direction=0
        return None

def check():
    accepted=0;rejected=0
    for direction,base,proved in product((-1,1),(0,2**32-50,MOD-200),(False,True)):
        c=DPLL(phase_proved=proved)
        for i in range(3):
            stamp=(base+i*125)%MOD
            desired_age=18+direction*12
            out=c.vote(edge=stamp,reference=(stamp+desired_age)%MOD,epoch=1,single=True,coherent=True,owns=True)
            if not proved:assert out is None
        if proved:
            assert out==25+direction
            c.finish(out,write_ok=True,gate_ok=True,readback_ok=True)
            assert c.vote(edge=None,reference=None,epoch=2,single=False,coherent=False,owns=True,rf_correction=True)==25
            c.finish(25,write_ok=True,gate_ok=True,readback_ok=True)
            assert c.cooldown==24 and not c.debt
            for i in range(24):
                stamp=(base+1000+i*125)%MOD
                assert c.vote(edge=stamp,reference=(stamp+30)%MOD,epoch=1,single=True,coherent=True,owns=True) is None
            accepted+=1
        else:rejected+=1
    for gates in product((False,True),repeat=3):
        c=DPLL(phase_proved=True,awaiting=26)
        result=c.finish(26,write_ok=gates[0],gate_ok=gates[1],readback_ok=gates[2])
        if all(gates):assert result is None and c.debt and not c.dirty
        else:assert result=='restore_original' and c.debt and c.dirty
    # Never integrate duplicate, stale, multi-edge, wrong epoch or RF correction.
    for kind in ('duplicate','stale','multiple','epoch','rf','uncoherent','stationary'):
        c=DPLL(phase_proved=True,last_edge=100,accumulator=30,streak=2,direction=1)
        kwargs=dict(edge=225,reference=255,epoch=1,single=True,coherent=True,owns=True)
        if kind=='duplicate':kwargs.update(edge=100)
        if kind=='stale':kwargs.update(reference=350)
        if kind=='multiple':kwargs.update(single=False)
        if kind=='epoch':kwargs.update(epoch=2)
        if kind=='rf':kwargs.update(rf_correction=True)
        if kind=='uncoherent':kwargs.update(coherent=False)
        if kind=='stationary':kwargs.update(edge=None,reference=None,single=False)
        assert c.vote(**kwargs) is None and not c.awaiting and c.accumulator==0
        rejected+=1
    return dict(confirmed_model_pulses=accepted,blocked_votes=rejected,completion_outcomes=8,physical_tested=False)
if __name__=='__main__':print(check())
