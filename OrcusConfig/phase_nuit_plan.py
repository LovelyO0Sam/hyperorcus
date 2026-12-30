"""8 kHz single-window planner. All times in us, relative to S or R.
No hardware backend. Budgets are inputs, never assumed to be device timings.
"""
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Plan:
    start: int
    interval: int
    wireless: bool

    @property
    def pair(self):
        p = (self.start + (75 if self.wireless else 0)) % 125
        return p, (p+self.interval)%125

    @property
    def read(self):
        return self.start+self.interval+1

    @property
    def check(self):
        return self.read+15

    @property
    def timer_ticks(self):
        d = self.interval*16
        return (32,96,156,d+16,d+36,d+96,d+256)


def latest(*, wireless, publish, guard, switch, rearm, shift=0):
    """Fixed D. A delayed reservation must still fit the same report.
    rearm is total time after final check including publication if serialized.
    """
    if not all(isfinite(x) and x>=0 for x in (publish,guard,switch,rearm)):
        raise ValueError("invalid timing budget")
    if type(shift) is not int or shift<0:
        raise ValueError("invalid reservation slip")
    d = 56 if wireless else 46
    if 9.75+switch >= d-1 or d+16+rearm >= 122:
        return None
    for t in range(124,-1,-1):
        slot = Plan(t,d,wireless)
        if slot.check+publish+guard+shift <= 125:
            return slot
    return None


def decode(rx):
    """Decode a completed 9-byte full-duplex capture before mode/quality policy."""
    if len(rx)!=9 or rx[2] not in (0xb7,0xbf):
        raise ValueError("invalid capture")
    return dict(motion=rx[1],x=int.from_bytes(rx[3:5],"little",signed=True),
                y=int.from_bytes(rx[5:7],"little",signed=True),quality=rx[7],raw_sum=rx[8])
