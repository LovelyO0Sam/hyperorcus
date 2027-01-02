"""Offline reachability model for ORCUS frame feedback / wireless phase loop.

This is a discrete-event model, not a measurement. It answers one question:
if the only feedback available is the *per-SPI-burst* callback (which the
0.0.1.9 mouse really has), how close can a phase loop get to SensorLock?

Chain established by read-only disassembly (see SENSORLOCK_GAP.md):
  sensor frame -> SPI burst complete -> 0x0E07EEE0 decoder
  -> k_msgq_put(0x2300DE70) -> 0x0E07EF64 thread -> 0x0E072D64 callback
There is no MOTION-edge / frame-capture timestamp in that chain.

Timing legs come from the XBAB SensorLock article: about 28 us sensor
processing, 5 us SPI burst, 37 us wired capture->USB and 80 us wireless.
The remaining 4/47 us is commit/radio, used here as a model constant.

Run `python phase_loop.py` for the comparison table; assertions act as tests.
"""
from collections import Counter
import math
import statistics

PROCESS_US = 28.0
SPI_US = 5.0
COMMIT_US = 4.0
RADIO_US = 43.0
REPORT_RATES = (1000, 2000, 4000, 8000)
FRAME_RATES = (12000, 20000)
CYCLES = 4000


def deadlines(report_hz, wireless):
    """Latest capture that can still reach report n, and the read window."""
    report = 1e6 / report_hz
    radio = RADIO_US if wireless else 0.0
    # capture + process + spi + radio + commit == report boundary
    usable = COMMIT_US + SPI_US + PROCESS_US + radio
    return report, usable


def simulate(report_hz, frame_hz, drift_ppm=0.0, capture_locked=False,
             wireless=False, cycles=CYCLES, read_lead_us=None):
    """Per-report frame counts and capture->USB latencies.

    capture_locked=False: frames run on their own RC oscillator. The SPI read
    phase is fixed relative to USB (the best a read-phase loop can do), but the
    frame capture phase is free-running.
    capture_locked=True: captures are phase-locked to the report boundary
    (SensorLock / Frame Sync), one fresh frame per report.
    read_lead_us: if the SPI burst starts this long before the report boundary,
    a frame that has not finished processing misses the whole cycle. None means
    an ideal, always-on-time read (the upper bound for a read-phase loop).
    """
    report, usable = deadlines(report_hz, wireless)
    frame = 1e6 / frame_hz * (1.0 + drift_ppm / 1e6)
    counts, latencies = [], []
    previous = None
    for n in range(1, cycles + 1):
        boundary = n * report
        if capture_locked:
            capture = boundary - usable
            k = n - 1
        else:
            k = math.floor((boundary - usable) / frame)
            capture = k * frame
        if read_lead_us is not None:
            # Read too early for the frame's 28 us processing: lose the slot.
            if boundary - read_lead_us < capture + PROCESS_US:
                capture -= report
                k -= 1
        if previous is not None:
            counts.append(k - previous)
        latencies.append(boundary - capture)
        previous = k
    return counts, latencies


def summary(report_hz, frame_hz, drift_ppm=0.0, capture_locked=False,
            wireless=False, read_lead_us=None):
    counts, lat = simulate(report_hz, frame_hz, drift_ppm, capture_locked,
                           wireless, read_lead_us=read_lead_us)
    return dict(report_hz=report_hz, frame_hz=frame_hz, drift_ppm=drift_ppm,
                locked=capture_locked, wireless=wireless,
                frame_counts=dict(sorted(Counter(counts).items())),
                latency_mean=round(statistics.fmean(lat), 2),
                latency_stdev=round(statistics.pstdev(lat), 2),
                latency_p99=round(sorted(lat)[int(len(lat) * 0.99)], 2))


def table():
    return [summary(r, f, 0.0, locked)
            for r in REPORT_RATES for f in FRAME_RATES for locked in (False, True)]


def check():
    for row in table():
        if row['locked']:
            assert row['frame_counts'] == {1: CYCLES - 1}, row
            assert row['latency_stdev'] < 0.01, row
            assert row['latency_mean'] == 37.0, row
    open_row = next(r for r in table()
                    if r['report_hz'] == 8000 and r['frame_hz'] == 20000 and not r['locked'])
    assert set(open_row['frame_counts']) == {2, 3}, open_row
    assert open_row['latency_stdev'] > 10.0, open_row
    assert open_row['latency_mean'] > 37.0, open_row
    # RC drift sweeps the phase but does not change the aliasing band:
    # read-phase feedback alone cannot remove it.
    drift = summary(8000, 20000, 3000.0)
    assert set(drift['frame_counts']) == {2, 3}, drift
    # A read that is too early loses whole slots, which IS what a read-phase
    # loop can fix (but it cannot fix the 2/3-frame aliasing).
    late = summary(8000, 20000, 0.0, read_lead_us=9.0)
    early = summary(8000, 20000, 0.0, read_lead_us=110.0)
    assert early['latency_mean'] > late['latency_mean'] + 50, (late, early)
    # Wireless adds only the radio leg once captures are locked.
    wired = summary(8000, 20000, 0.0, True)
    wireless = summary(8000, 20000, 0.0, True, True)
    assert wireless['latency_mean'] == 80.0, wireless
    assert round(wireless['latency_mean'] - wired['latency_mean'], 2) == RADIO_US
    return True


if __name__ == '__main__':
    assert check()
    print('mode             report  frame  frames/report  latency mean/std/P99 (us)')
    for row in table():
        if row['frame_hz'] != 20000:
            continue
        print('%-16s %5d  %5d  %-13s %7.2f /%6.2f /%7.2f' % (
            'capture-locked' if row['locked'] else 'burst feedback',
            row['report_hz'], row['frame_hz'],
            ','.join(f'{k}:{v}' for k, v in row['frame_counts'].items()),
            row['latency_mean'], row['latency_stdev'], row['latency_p99']))
    print('\n8k / 20k, read 9us vs 110us before boundary:',
          summary(8000, 20000, 0.0, read_lead_us=9.0)['latency_mean'],
          summary(8000, 20000, 0.0, read_lead_us=110.0)['latency_mean'])
    print('8k / 20k capture-locked wireless:', summary(8000, 20000, 0.0, True, True))
    print('Model only: no ORCUS timing measurement is implied.')
