"""Synthetic host displacement model for the A/C pulse discriminator.

Not a sensor model. It shows what pulse_compare.py should see if a free-running
93.75/100 us sensor is polled at 8 kHz versus if each poll is preceded by a
frame restart that yields exactly one frame per poll.
"""
import math, statistics


def analyze(values):
    p3, p4 = [], []
    for i in range(0, len(values) - 95, 96):
        window = values[i:i + 96]
        total = sum(window)
        if total <= 0:
            continue
        for period, out in ((3, p3), (4, p4)):
            sums = [0.0] * period
            for k, v in enumerate(window):
                sums[k % period] += v
            out.append((max(sums) - min(sums)) * period / total)
    return statistics.median(p3), statistics.median(p4)


def free_running(n, frame_us, poll_us=125.0):
    """Frames are counted in each poll interval; d=1 count per frame."""
    vals = []
    for i in range(n):
        lo, hi = i * poll_us, (i + 1) * poll_us
        first = math.floor(lo / frame_us) + 1
        last = math.floor(hi / frame_us)
        vals.append(max(0, last - first + 1))
    return vals


def triggered(n):
    return [1] * n


if __name__ == "__main__":
    for name, frame in (("base 93.75us", 93.75), ("fixed10000 100us", 100.0)):
        p3, p4 = analyze(free_running(8000, frame))
        print(f"{name}: p3={p3:.4f} p4={p4:.4f}")
    print("triggered: p3=%.4f p4=%.4f" % analyze(triggered(8000)))
