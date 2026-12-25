"""Independent offline timeline model of the beta7 wired SOF trim control law.

NOT an instruction-level emulation and NOT a latency measurement. It reproduces the
discrete control law in OrcusConfig/wired.py (zero_sof_trim) to test falsifiable
claims about clamp width and missing-SOF tolerance under injected failures.

Reference law (wired.py:73-116):
  observed = wrap(SOF_ts - SPI_ts + period - current_CC0, period)
  error    = wrap(observed - lead, period)
  delta    = clamp(error, sat_bits)          # ssat r0,#4,r0 => -8..+7
  new_interval = period + delta
  guard: never program if timer count >= 80; restore stock after 4 missed SOFs
"""
import math, random, statistics, json

def wrap(x, period):
    x %= period
    if x > period // 2: x -= period
    return x

def clamp(x, bits):
    lo, hi = -(1 << (bits-1)), (1 << (bits-1)) - 1
    return max(lo, min(hi, x))

def run(*, period=125, lead=48, sat_bits=4, miss_tolerance=4,
        ticks=800, seed=7, ppm=0, sof_drop=0.02, phase_step=None,
        host_jitter=1, handler_min=5, handler_max=8):
    rng = random.Random(seed)
    host = period // 2                 # host SOF grid (device-local time base)
    dev = 0.0                          # report timer tick grid
    interval = period
    drift = ppm * 1e-6
    errors, intervals, restores, late, misses = [], [], 0, 0, 0
    missing = 0
    last_cc0 = period
    for n in range(ticks):
        # device tick happens at 'dev'; motion DMA timestamp = handler latency later
        dma = dev + rng.randrange(handler_min, handler_max)
        # next host SOF after dma
        host_next = host
        while host_next < dma:
            host_next += period * (1 + drift) + rng.choice((0,0,0,1,-1)) * host_jitter
        sof_dropped = rng.random() < sof_drop
        host = host_next
        if phase_step and n == ticks // 2:
            host += phase_step                 # injected phase jump (mode switch / clock fallback)
        measured = None if sof_dropped else wrap(host - dma, period)
        if measured is None:
            missing += 1
            if missing >= miss_tolerance:
                interval = period              # 'stale' -> restore stock compare
                restores += 1
                missing = 0
            delta = 0
        else:
            missing = 0
            # The firmware removes the correction already executed at this compare:
            err = wrap(measured + period - last_cc0 - lead, period)
            delta = clamp(err, sat_bits)
            interval = period + delta
            # 'late' guard: no program if timer count >= 80 us
            if dma % period >= 80:
                late += 1
                interval = period
                delta = 0
        intervals.append(interval)
        errors.append(abs(wrap(measured - lead, period)) if measured is not None else None)
        last_cc0 = interval
        dev += interval
    obs = [e for e in errors if e is not None]
    return dict(sat_bits=sat_bits, miss_tolerance=miss_tolerance, lead=lead, period=period,
                mean_err=round(statistics.fmean(obs),3), max_err=round(max(obs),3),
                p95_err=round(sorted(obs)[int(.95*len(obs))],3),
                interval_min=min(intervals), interval_max=max(intervals),
                out_of_stock_band=sum(1 for i in intervals if not (period-8 <= i <= period+7)),
                restores=restores, late_guard=late, samples=len(obs))

def converge(*, sat_bits, lead=48, period=125, step=60, seed=11):
    """Steps until |phase error - lead| <= 5 after a one-off phase jump."""
    rng=random.Random(seed); host=period//2; dev=0.0; interval=period; last=period
    target=None
    for n in range(200):
        dma=dev+6
        while host<dma: host+=period
        if n==0: host+=step
        measured=wrap(host-dma,period)
        err=wrap(measured+period-last-lead,period)
        interval=period+clamp(err,sat_bits); last=interval; dev+=interval
        if abs(wrap(measured-lead,period))<=5: return n+1
    return None

if __name__=='__main__':
    print('=== Clamp width sweep (independent offline model; NOT a latency measurement) ===')
    rows=[]
    for bits in (3,4,5,6):
        r=run(sat_bits=bits); r['converge_steps']=converge(sat_bits=bits)
        rows.append(r); print(r)
    print('\n=== Missing-SOF tolerance sweep, sat_bits=4 (current) ===')
    for tol in (2,4,6,8):
        r=run(miss_tolerance=tol); print(r)
    print('\n=== Failure injection at current law: ppm drift / drops / phase jump ===')
    for ppm in (-80,-40,0,40,80):
        for drop in (0.0,0.05,0.2):
            r=run(ppm=ppm,sof_drop=drop,phase_step=40)
            print('ppm=%4d drop=%.2f mean=%.2f max=%.2f restores=%d out_band=%d'%(
                ppm,drop,r['mean_err'],r['max_err'],r['restores'],r['out_of_stock_band']))
