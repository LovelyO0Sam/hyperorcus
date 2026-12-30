# Design model only: not an ORCUS sensor model, not deployable code.
# One slot's gates are fixed at 46/50 (nominal) or 46/50/56
# (pulse/restore). SPI completion here is a software report, not a verified
# physical sensor register value; uncertain completion demands snapshot restore.
from dataclasses import dataclass
from itertools import product
NOMINAL=25
@dataclass
class S:
    phase:int=25 # proposed #91 marker, values 24/26 = pending
    budget:int=0
    u:int|None=25 # modeled known intended U; None means uncertainty
    vote:int=0
    fault:bool=False
    counted:int=0
    active:bool=True
    def reserve(self,d):
        assert d in (24,26)
        if self.active and not self.fault and self.phase==25 and self.budget<4:
            self.phase=d
    def lose_rf(self):
        if self.phase<128:self.phase=25
        self.vote=0
    def abort(self):
        self.fault=True;self.u=None;self.vote=0
    def choose(self,qualified):
        if not self.active:return 'off',[]
        if self.fault:return 'fault',[]
        if self.phase==131: # forced restore independent of RF and remaining budget
            self.phase=132;return 'restore',[0x41,25,0x40]
        if self.phase in (24,26) and qualified and self.budget<4:
            d=self.phase;self.phase=128;self.budget+=1
            return 'pulse',[0x41,d,0x40]
        if self.phase in (24,25,26):
            self.phase=25;return 'nominal',[0x41,0x40]
        self.abort();return 'fault',[]
    def completion(self,kind,which,value,ok):
        if self.fault:return
        if not ok:self.abort();return
        if which=='u':
            wanted=128 if kind=='pulse' else 132
            if self.phase!=wanted:self.abort();return
            self.u=value;self.phase=129 if kind=='pulse' else 133
        elif which=='close' and kind!='nominal':
            expected=129 if kind=='pulse' else 133
            if self.phase!=expected:self.abort();return
            self.phase=130 if kind=='pulse' else 134
            if kind=='pulse':self.counted+=1
    def wrap(self,kind,valid,nominal_vote=0):
        if self.fault:return
        if not valid:self.abort();return
        if kind=='pulse' and self.phase==130:
            self.phase=131;self.vote=0
        elif kind=='restore' and self.phase==134 and self.u==25:
            self.phase=25;self.vote=0
        elif kind=='nominal' and self.phase==25 and self.u==25:
            self.vote=nominal_vote
        else:self.abort()
    def rf_can_claim(self):return self.active and not self.fault and self.phase<128
    def snapshot_restore(self,stock_u):
        # A model of confirmed snapshot restoration and deactivation.
        # Stock U is the captured original, not an assumed 25.
        self.u=stock_u;self.phase=25;self.fault=False;self.vote=0;self.active=False

def frame(s,qualified,fail='none',rf_loss='none',nominal_vote=1):
    kind,ops=s.choose(qualified)
    assert kind!='fault'
    if rf_loss=='after_choice':s.lose_rf()
    if fail=='open':s.abort();return kind,ops
    if kind!='nominal':
        s.completion(kind,'u',ops[1],fail!='u')
        if s.fault:return kind,ops
        if rf_loss=='after_u':s.lose_rf()
        s.completion(kind,'close',0x40,fail!='close')
    elif fail=='close':s.abort()
    if s.fault:return kind,ops
    if rf_loss=='after_close':s.lose_rf()
    s.wrap(kind,fail!='wrap',nominal_vote if rf_loss=='none' else 0)
    return kind,ops

def check():
    cycles=0;failures=0;steady=0
    for direction,budget,loss in product((24,26),range(4),('none','after_choice','after_u','after_close')):
        s=S(budget=budget);s.reserve(direction)
        k,x=frame(s,True,rf_loss=loss)
        assert k=='pulse' and s.phase==131 and s.counted==1 and s.budget==budget+1 and not s.rf_can_claim() and s.vote==0
        k,x=frame(s,False,rf_loss=loss)
        assert k=='restore' and x==[0x41,25,0x40] and s.phase==25 and s.u==25 and s.vote==0 and s.counted==1 and s.rf_can_claim()
        k,x=frame(s,False);assert k=='nominal' and x==[0x41,0x40] and s.vote==1
        cycles+=1
    for direction,budget,where,fail,loss in product((24,26),range(4),('pulse','restore'),('open','u','close','wrap'),('none','after_choice','after_u','after_close')):
        s=S(budget=budget);s.reserve(direction)
        if where=='restore':frame(s,True);assert s.phase==131
        before=s.counted
        k,x=frame(s,where=='pulse',fail,loss)
        assert k==where and s.fault and s.u is None and s.vote==0 and not s.rf_can_claim()
        # Completed gate can count before wrap failure; never double count.
        assert s.counted==before+int(where=='pulse' and fail=='wrap')
        s.snapshot_restore(0x32);assert not s.active and s.u==0x32 and not s.rf_can_claim() and s.choose(False)==('off',[])
        failures+=1
    for direction,budget,qualified in product((24,26),range(5),(False,True)):
        s=S(budget=budget);s.reserve(direction)
        if budget==4 or not qualified:
            k,x=frame(s,qualified);assert k=='nominal' and x==[0x41,0x40] and s.budget==budget
            steady+=1
    return dict(pulse_restore_nominal_sequences=cycles,uncertain_completion_fault_and_restore=failures,nominal_ineligible_or_exhausted=steady,physical_verified=False)
if __name__=='__main__':print(check())
