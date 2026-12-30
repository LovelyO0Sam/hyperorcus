"""Analyze externally captured edges in one clock domain. No USB/HID access."""
import argparse
import csv
import json
import math
import statistics
from bisect import bisect_right
from collections import defaultdict


def summary(values):
    if not values:
        return None
    values = sorted(values)
    return dict(n=len(values), median_us=statistics.median(values),
                p99_us=values[math.ceil(.99*len(values))-1], max_us=values[-1])


def circular(values, period):
    values = list(values)
    out = dict(n=len(values))
    if len(values) < 2:
        return out
    angles = [math.tau*(v%period)/period for v in values]
    x = statistics.mean(map(math.cos,angles))
    y = statistics.mean(map(math.sin,angles))
    strength = math.hypot(x,y)
    out['concentration'] = round(strength,6)
    if strength > 1e-6:
        center = math.atan2(y,x)*period/math.tau
        out['phase_us'] = round(center%period,6)%period
        out['absolute_circular_deviation'] = summary(
            [abs(math.remainder(v-center,period)) for v in values])
    return out


def analyze(rows, period):
    if not math.isfinite(period) or period <= 0:
        raise ValueError('Expected a positive report period in microseconds')
    edges = {key: [] for key in ('spi','motion','rx','sof','usb')}
    last = -math.inf
    for row in rows:
        t = float(row['time_us'])
        event = row['event']
        if event not in edges or not math.isfinite(t) or t < last:
            raise ValueError(f'Invalid or out-of-order edge {row}')
        if edges[event] and edges[event][-1] == t:
            raise ValueError(f'Duplicate edge {row}')
        edges[event].append(t)
        last = t

    def phase(source, reference):
        # Only complete, contiguous reference intervals are eligible.
        src, ref = edges[source], edges[reference]
        groups = defaultdict(list)
        empty = multiple = rejected = 0
        for a,b in zip(ref,ref[1:]):
            if abs((b-a)-period) > period*.1:
                rejected += 1
                continue
            i,j = bisect_right(src,a), bisect_right(src,b)
            count = j-i
            if not count:
                empty += 1
            else:
                groups[count].append([b-t for t in src[i:j]])
                multiple += int(count > 1)
        total = len(ref)-1
        eligible = total-rejected
        singles = groups.get(1, [])
        histogram = {str(k):len(v) for k,v in sorted(groups.items())}
        if empty:
            histogram['0'] = empty
        out = dict(single=summary([v[0] for v in singles]), empty=empty,
                   multiple=multiple, rejected_intervals=rejected,
                   eligible_intervals=eligible,
                   reference_fraction=eligible/total,
                   covered_fraction=(eligible-empty)/eligible if eligible else 0.0,
                   single_fraction=len(singles)/eligible if eligible else 0.0,
                   edge_count_histogram=histogram, phase_by_count={})
        for count, windows in sorted(groups.items()):
            # Retain the per-ordinal phase instead of dropping all multi-edge
            # windows. Each group is conditional on its observed edge count.
            # Harmonic phase folds evenly spaced edges onto period/count; a
            # concentrated result is NOT proof of spacing or a frame clock.
            group = dict(windows=len(windows),
                         eligible_fraction=len(windows)/eligible,
                         ordinal_phases=[circular(v,period) for v in zip(*windows)])
            if count > 1 and len(windows) >= 2:
                group['harmonic_phase'] = circular(
                    [v for window in windows for v in window], period/count)
                group['within_window_gaps_us'] = summary(
                    [a-b for window in windows for a,b in zip(window,window[1:])])
            out['phase_by_count'][str(count)] = group
        # Keep existing one-to-one output only for fully observed reference
        # windows, with repeated samples. Sparse phases remain descriptive
        # evidence in their group and cannot masquerade as one-to-one sync.
        if not rejected and len(singles) == eligible and eligible >= 2:
            out.update(circular([v[0] for v in singles],period))
        return out

    if len(edges['spi']) < 2 and len(edges['sof']) < 2:
        raise ValueError('Need two or more SPI or reference SOF edges')
    result = dict(edges={k:len(v) for k,v in edges.items()}, period_us=period)
    for source,reference in [('motion','spi'),('spi','sof'),('rx','sof'),('usb','sof')]:
        if edges[source] and len(edges[reference]) >= 2:
            result[source+'_before_'+reference] = phase(source,reference)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv_file')
    parser.add_argument('--period-us',type=float,required=True)
    args = parser.parse_args()
    with open(args.csv_file,encoding='utf-8-sig',newline='') as f:
        print(json.dumps(analyze(csv.DictReader(f),args.period_us),indent=2))
