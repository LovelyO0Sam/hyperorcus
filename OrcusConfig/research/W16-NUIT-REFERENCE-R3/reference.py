"""Independent, offline model based on Nuitfanee's published design.
No hardware backend, register writes, firmware bytes, HID, or flash operations.
Times in 1/16-us integer ticks unless explicitly named otherwise.
"""
from dataclasses import dataclass

P=2000
@dataclass(frozen=True)
class Schedule:
    start:int
    first:int
    second:int
    switch:int
    read:int
    check:int
    finish:int


def schedule(*, write_overhead, read_pause, read_overhead, switch_cost, publish, guard, rearm, shift=0):
    # ORCUS 8 Mbps: 16 ticks per byte; 2-byte write and 9-byte burst.
    # User provides bounded costs; these are not measured device timings.
    vals=(write_overhead,read_pause,read_overhead,switch_cost,publish,guard,rearm,shift)
    if any(type(v) is not int or v<0 for v in vals):raise ValueError('integer nonnegative budgets required')
    # Keep reference D=46 us and the 4 us command separation. Read address/data
    # gap must be at least 1 us. A switch starts only after both writes complete.
    d=46*16; first=32; second=96; switch=156; read=d+16; check=d+256
    if read_pause<16 or 32+write_overhead>second-first or second+32+write_overhead>switch:return None
    if switch+switch_cost>=d-16:return None
    if read+9*16+read_pause+read_overhead>check:return None
    if check+rearm>=P-48:return None
    last=P-check-publish-guard-shift
    if last<0:return None
    start=(last//16)*16+shift
    return Schedule(start,start+first,start+second,start+switch,start+read,start+check,start+check+publish)


class SofTracker:
    # Frame numbers mod 16384; timestamps in microseconds in this class.
    def __init__(self): self.reset()
    def reset(self):self.frame=self.ref=self.last_t=None;self.small=[];self.big=[]
    def observe(self,f,t):
        if type(f) is not int or not 0<=f<16384 or type(t) is not int or t<0: self.reset();return None
        if self.last_t is not None and t<self.last_t:self.reset();return None
        if self.frame is None:self.frame,self.ref,self.last_t=f,t,t;return t
        step=(f-self.frame)%16384
        if step==0:return self.ref  # duplicate must not refresh timestamp
        predicted=self.ref+125*step;delta=t-predicted
        if step>8 or abs(delta)>1000:self.reset();return None
        self.ref=predicted;self.frame=f;self.last_t=t
        if abs(delta)<=8:
            self.big=[];self.small.append(delta)
            if len(self.small)==8:
                total=sum(self.small)
                if abs(total)>=16:self.ref+=1 if total>0 else -1
                self.small=[]
        else:
            self.small=[]
            if self.big and (self.big[-1]>0)!=(delta>0):self.big=[]
            self.big.append(delta)
            if len(self.big)==64:
                self.ref+=min(self.big,key=abs);self.big=[]
        return self.ref
    def fresh(self,now):return self.last_t is not None and 0<=now-self.last_t<20000


class SamplePolicy:
    """Reference status/quality policy, not independent frame/exposure proof."""
    def __init__(self):self.valid=0;self.active=0;self.last_quality=None;self.repeats=0;self.state='preparing'
    def accept(self,rx,*,tx_amount,rx_amount,ended,token_matches):
        if self.state in ('wait_quality','wait_mode','wait_lift','diagnose','fault'):return None
        if not (ended and token_matches and tx_amount==rx_amount==9 and len(rx)==9 and rx[2] in (0xB7,0xBF)):
            self.state='fault';return None
        m=rx[1]; q=rx[7];x=int.from_bytes(rx[3:5],'little',signed=True);y=int.from_bytes(rx[5:7],'little',signed=True)
        self.repeats=self.repeats+1 if q==self.last_quality else 1;self.last_quality=q
        if q<=94:self.active=0;self.state='wait_quality';return None
        if m&8:self.active=0;self.state='wait_lift';return None
        normal=bool(m&4);moving=bool(m&128)
        if normal and moving and (x or y):self.active=1600;self.repeats=0
        elif not normal:self.active=0
        else:self.active=max(0,self.active-1)
        if self.repeats>=16:self.state='diagnose';return None
        self.valid+=1;self.state='running' if self.valid>=3 else 'preparing'
        result=(x,y) if moving else (0,0)
        if not normal:self.state='wait_mode'  # last accepted sample never replayed
        return result
