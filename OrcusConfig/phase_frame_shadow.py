"""Shadow 8 kHz frame controller. No register, firmware or device IO."""
from dataclasses import dataclass
import math
import json

PERIOD = 125.0


@dataclass(frozen=True)
class Sample:
    slot: int
    frame: int
    capture: float
    ready: float
    spi: float
    spi_end: float
    armed: float
    poll: float
    tx: float | None = None
    rx: float | None = None


class ShadowLoop:
    """All times in us on one clock. Correction applies to next interval only."""
    def __init__(self, wireless, *, target=4., guard=2., step=1.25):
        if not (0 < guard < target < PERIOD/2 and 0 < step <= guard):
            raise ValueError('invalid model bounds')
        self.wireless = wireless
        self.target, self.guard, self.step = target, guard, step
        self.last = None
        self.reference = None
        self.state = 'acquiring'
        self.good = 0
        self.integral = 0.

    def observe(self, s):
        if self.state == 'fault':
            return None
        chain = [s.capture,s.ready,s.spi,s.spi_end]
        if self.wireless:
            chain.extend([s.tx,s.rx])
        chain.extend([s.armed,s.poll])
        prev = self.last
        if (any(t is None or not math.isfinite(t) for t in chain)
                or any(a >= b for a,b in zip(chain,chain[1:]))
                or (not self.wireless and (s.tx is not None or s.rx is not None))
                or s.poll-s.capture >= PERIOD
                or s.poll-s.armed < self.guard
                or (self.wireless and s.tx-s.spi_end < self.guard)
                or (prev and (s.slot != prev.slot+1 or s.frame != prev.frame+1
                    or abs(s.poll-prev.poll-PERIOD) > self.guard
                    or s.capture <= prev.poll))):
            self.state = 'fault'
            return None
        # Do not mistake a stable sensor-to-SPI gap for host lock.
        phases = [s.poll-s.spi,s.ready-s.capture,s.poll-s.armed]
        if self.wireless:
            phases.extend([s.poll-s.tx,s.poll-s.rx])
        if self.reference is None:
            self.reference = phases
        if any(abs(a-b) > self.guard for a,b in zip(phases,self.reference)):
            self.state = "fault"
            return None
        self.last = s
        # Positive slack error means an early frame. Lengthen its next
        # interval. Integrate small offsets to overcome quantization.
        error = s.spi-s.ready-self.target
        if s.spi-s.ready < self.guard or abs(error) > 12:
            self.state = 'fault'
            return None
        self.good = self.good+1 if abs(error) <= self.step else 0
        self.state = 'tracking' if self.good >= 32 else 'acquiring'
        u = max(-self.step, min(self.step, error/2+self.integral))
        correction = self.step * round(u/self.step)
        self.integral = u-correction
        return correction


def synthetic(wireless, ppm, count=8000):
    # Illustrative stage times only. SPI and radio follow an ideal host.
    loop = ShadowLoop(wireless)
    capture = PERIOD-(87 if wireless else 45)-6
    errors = []
    tracked = 0
    for k in range(count):
        poll = (k+1)*PERIOD
        spi = poll-(55 if wireless else 13)
        s = Sample(k,k,capture,capture+28,spi,spi+5,poll-4,poll,
                   poll-47 if wireless else None,poll-9 if wireless else None)
        change = loop.observe(s)
        if change is None:
            break
        if loop.state == 'tracking':
            tracked += 1
        if k >= 128:
            errors.append(abs(spi-s.ready-loop.target))
        capture += PERIOD*(1+ppm/1e6)+change
    return dict(wireless=wireless,ppm=ppm,state=loop.state,tracked=tracked,
                max_error_after_128_us=max(errors,default=None),synthetic=True)


if __name__ == '__main__':
    print(json.dumps([synthetic(w,d) for w in (False,True)
                      for d in (-500,0,500)],indent=2))


