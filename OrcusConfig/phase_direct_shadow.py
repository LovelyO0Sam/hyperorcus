"""Offline USB deadline and signed RF-loop reference. No hardware access.

Independent engineering model using microseconds and idealized timestamps.
It has no HID transport, register mapping or ACK serialization.
"""
from collections import deque
from math import isfinite, trunc
from phase_servo import wrap


class Grid:
    def __init__(self):
        self.edge=None
        self.period=125.

    def sample(self,t):
        if not isfinite(t):
            raise ValueError('bad SOF')
        if self.edge is None:
            self.edge=t
            return False
        n=round((t-self.edge)/self.period)
        if not 1<=n<=64:
            self.edge,self.period=t,125.
            return False
        self.edge+=n*self.period
        residual=t-self.edge
        if not -3<=residual<=5:
            return False
        self.edge+=residual*(.5 if residual<0 else .0625)
        self.period=max(124.9,min(125.1,self.period+residual/(256*n)))
        return True


class ShadowPLL:
    """One correction outstanding. Lost feedback blocks further steps
    until confirmation or a new link epoch. No device actuation."""
    def __init__(self,target,epoch):
        if not isfinite(target) or not 0<target<125 or not epoch:
            raise ValueError('target and link identity required')
        self.target,self.epoch=target,epoch
        self.grid=Grid()
        self.inflight=None
        self.last=None
        self.serial=0
        self.restart()

    def restart(self):
        self.locked=False
        self.filtered=0.
        self.outliers=0
        self.age=0

    def frame(self,sof,rx,*,capable=True):
        if not isfinite(rx) or not 0<=rx-sof<125 or not capable:
            self.restart()
            return
        gap=rx-self.last if self.last is not None else None
        self.last=rx
        if not self.grid.sample(sof) or gap is None or gap<=0 or gap>1100:
            self.restart()
            return
        if self.inflight is not None:
            return
        err=wrap(rx-self.grid.edge-self.target,self.grid.period)
        if self.locked:
            diff=wrap(err-self.filtered,self.grid.period)
            if abs(diff)>16:
                self.outliers+=1
                if self.outliers>=16:
                    self.restart()
                return
            self.outliers=0
            self.filtered+=diff/4
        else:
            self.filtered=err
            self.locked=abs(err)<=3
        self.age+=1
        if abs(self.filtered)<=1.5 or (self.locked and self.age<4):
            return
        limit=4 if self.locked else 8
        step=max(-limit,min(limit,trunc(-self.filtered/2)))
        if not step:
            step=-1 if self.filtered>0 else 1
        self.serial+=1
        self.inflight=(self.epoch,self.serial,step)
        self.age=0
        return self.inflight

    def confirm(self,token):
        if self.inflight is None or token!=self.inflight:
            return False
        self.filtered+=token[2]
        self.inflight=None
        return True


class ShadowEndpoint:
    """Bounded pending input with button boundaries and one USB owner."""
    def __init__(self):
        self.pending=deque()
        self.busy=None
        self.retry=None

    def put(self,buttons,x,y,wheel):
        if self.pending and self.pending[-1][0]==buttons:
            _,a,b,c=self.pending.pop()
            x,y,wheel=x+a,y+b,wheel+c
        elif len(self.pending)+int(self.busy is not None or self.retry is not None)>=16:
            return False
        self.pending.append((buttons,x,y,wheel))
        return True

    def arm(self,*,active,sof_valid,fifo_ready):
        if not (active and sof_valid and fifo_ready) or self.busy is not None:
            return
        if self.retry is not None:
            self.busy,self.retry=self.retry,None
            return self.busy
        if not self.pending:
            return
        buttons,*data=self.pending.popleft()
        sent=[max(-limit,min(limit,v)) for v,limit in zip(data,(32767,32767,127))]
        if sent!=data:
            self.pending.appendleft((buttons,*(v-s for v,s in zip(data,sent))))
        self.busy=(buttons,*sent)
        return self.busy

    def complete(self,ok):
        if self.busy is None:
            return False
        if not ok:
            self.retry=self.busy
        self.busy=None
        return True


def simulate():
    trials=[]
    for initial in (-32,32):
        # Deliberately synthetic. Not a recommended offset for ORCUS.
        loop=ShadowPLL(72,'sim')
        phase=72+initial
        errors=[]
        for k in range(2048):
            phase=(phase+.025)%125
            token=loop.frame(k*125.,k*125.+phase)
            if token:
                phase=(phase+token[2])%125
                assert loop.confirm(token)
            if k>=128:
                errors.append(abs(wrap(phase-72)))
        assert loop.locked and max(errors)<3
        trials.append(dict(initial_error_us=initial,corrections=loop.serial,
                           synthetic_peak_us=round(max(errors),3)))
    return trials
