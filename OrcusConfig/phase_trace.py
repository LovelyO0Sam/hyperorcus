"""Analyze externally captured edges in one clock domain. No USB/HID access."""
import argparse
import csv
import json
import math
import statistics
from bisect import bisect_right


def summary(values):
    if not values:
        return None
    values = sorted(values)
    return dict(n=len(values), median_us=statistics.median(values),
                p99_us=values[math.ceil(.99*len(values))-1], max_us=values[-1])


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
        offsets = []
        empty = multiple = rejected = 0
        for a,b in zip(ref,ref[1:]):
            if abs((b-a)-period) > period*.1:
                rejected += 1
                continue
            i,j = bisect_right(src,a), bisect_right(src,b)
            if i == j:
                empty += 1
            elif j-i > 1:
                multiple += 1
            else:
                offsets.append(b-src[i])
        out = dict(single=summary(offsets), empty=empty, multiple=multiple,
                   rejected_intervals=rejected)
        if offsets:
            angles = [math.tau*v/period for v in offsets]
            x = statistics.mean(map(math.cos,angles))
            y = statistics.mean(map(math.sin,angles))
            strength = math.hypot(x,y)
            out['concentration'] = round(strength,6)
            if strength > 1e-6:
                center = math.atan2(y,x)*period/math.tau
                out['phase_us'] = round(center%period,6)%period
                out['absolute_circular_deviation'] = summary(
                    [abs(math.remainder(v-center,period)) for v in offsets])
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
