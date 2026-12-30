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


def _parameters(report_hz, frame_hz, drift_ppm, capture_locked,
                wireless, cycles, read_lead_us):
    if not (math.isfinite(report_hz) and report_hz > 0
            and math.isfinite(frame_hz) and frame_hz > 0):
        raise ValueError('Report and frame rates must be positive and finite')
    if not math.isfinite(drift_ppm) or drift_ppm <= -1e6:
        raise ValueError('Invalid frame-period drift')
    if not isinstance(cycles, int) or isinstance(cycles, bool) or cycles < 1:
        raise ValueError('cycles must be a positive integer')
    report, usable = deadlines(report_hz, wireless)
    downstream = usable - PROCESS_US
    lead = downstream if read_lead_us is None else read_lead_us
    if not math.isfinite(lead) or not 0 <= lead <= report:
        raise ValueError('SPI read lead must lie within one report period')
    # A read started too close to its USB deadline cannot reach that report.
    # Select the latest scheduled read that *could* have reached it.
    lag = math.ceil(max(0.0, downstream - lead) / report)
    frame = report if capture_locked else 1e6 / frame_hz * (1.0 + drift_ppm / 1e6)
    origin = -usable if capture_locked else 0.0
    return report, frame, origin, lead, lag


def simulate(report_hz, frame_hz, drift_ppm=0.0, capture_locked=False,
             wireless=False, cycles=CYCLES, read_lead_us=None):
    """Steady-state capture ages and newly sampled frame counts per report.

    Model assumptions only: periodic SPI reads instantaneously select the
    most recent completed sensor result; fixed processing/SPI/radio/commit
    legs; no device-specific FIFO, packet loss or physical motion onset.
    A positive drift_ppm lengthens the free-running frame period.

    capture_locked uses one frame per report at the ideal phase; requested
    frame_hz is only the free-running comparison rate in that case.

    read_lead_us places each SPI start before its nominal report boundary.
    Early reads may select older sensor frames without losing a USB slot.
    Late reads may miss that boundary and supply a subsequent report instead.
    The model includes captures/reads before t=0 (steady state).
    """
    report, frame, origin, lead, lag = _parameters(
        report_hz, frame_hz, drift_ppm, capture_locked,
        wireless, cycles, read_lead_us)
    counts, latencies = [], []
    previous = None
    for n in range(1, cycles + 1):
        boundary = n * report
        read_at = (n - lag) * report - lead
        # Read only processed frames on the actual frame grid, never subtract
        # a whole USB period from a capture running on a different oscillator.
        k = math.floor(math.nextafter((read_at - PROCESS_US - origin) / frame,
                                      math.inf))
        capture = origin + k * frame
        if previous is not None:
            counts.append(k - previous)
        latencies.append(boundary - capture)
        previous = k
    return counts, latencies


def summary(report_hz, frame_hz, drift_ppm=0.0, capture_locked=False,
            wireless=False, read_lead_us=None):
    report, frame, _, lead, lag = _parameters(
        report_hz, frame_hz, drift_ppm, capture_locked, wireless, CYCLES, read_lead_us)
    counts, lat = simulate(report_hz, frame_hz, drift_ppm, capture_locked,
                           wireless, read_lead_us=read_lead_us)
    return dict(report_hz=report_hz, frame_hz=frame_hz, drift_ppm=drift_ppm,
                locked=capture_locked, wireless=wireless,
                frame_period_us=frame, read_lead_us=lead, read_lag_slots=lag,
                frame_counts=dict(sorted(Counter(counts).items())),
                latency_mean=round(statistics.fmean(lat), 2),
                latency_stdev=round(statistics.pstdev(lat), 2),
                latency_p99=round(sorted(lat)[math.ceil(len(lat) * 0.99)-1], 2))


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
    # Early reads select older frames; too-late reads miss report deadlines.
    # Scheduling can improve either problem, but not eliminate 2/3 aliasing.
    late = summary(8000, 20000, 0.0, read_lead_us=9.0)
    early = summary(8000, 20000, 0.0, read_lead_us=110.0)
    assert early['latency_mean'] > late['latency_mean'] + 50, (late, early)
    assert early['read_lag_slots'] == late['read_lag_slots'] == 0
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
