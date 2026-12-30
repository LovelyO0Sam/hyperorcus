"""Bounded E7 acquisition. Each row is an independent, one-shot capture."""
from collections import Counter
from pathlib import Path
import argparse
import json
import subprocess
import sys
import time


def summarize(rows):
    counts = Counter()
    edges = Counter()
    intervals = []
    intervals_by_transition = {}
    same_spi_edges = Counter()
    spi_delta_by_edge = {}
    for row in rows:
        o = row['observation']
        counts['windows'] += 1
        if not o['valid']:
            counts['invalid'] += 1
            continue
        counts['valid'] += 1
        if o['events']:
            counts['windows_with_events'] += 1
        if any(not e['level'] for e in o['events']):
            counts['windows_with_falls'] += 1
        if o['event_overflow']:
            counts['overflow'] += 1
        else:
            counts['time_complete'] += 1
        events = o['events']
        counts['events'] += len(events)
        previous = None
        for event in events:
            kind = 'rise' if event['level'] else 'fall'
            edges[kind] += 1
            if previous is not None:
                delta = event['elapsed_ticks'] - previous['elapsed_ticks']
                transition = ('fall_to_rise' if event['level'] else 'rise_to_fall')
                intervals.append(delta)
                intervals_by_transition.setdefault(transition, []).append(delta)
                spi_delta = (event['spi_low'] - previous['spi_low']) & 255
                spi_delta_by_edge.setdefault(kind, Counter())[spi_delta] += 1
                if spi_delta == 0:
                    same_spi_edges[kind] += 1
            previous = event
    intervals.sort()
    return dict(counts=dict(counts), edges=dict(edges),
                edge_to_next_event_interval_ticks={
                    'n': len(intervals),
                    'min': intervals[0] if intervals else None,
                    'median': intervals[len(intervals) // 2] if intervals else None,
                    'p95': intervals[int((len(intervals) - 1) * .95)] if intervals else None,
                    'max': intervals[-1] if intervals else None,
                    'histogram': dict(Counter(intervals)),
                    'by_transition': {
                        k: dict(n=len(v), min=min(v), median=sorted(v)[len(v) // 2],
                                p95=sorted(v)[int((len(v) - 1) * .95)], max=max(v))
                        for k, v in intervals_by_transition.items()
                    },
                },
                unchanged_spi_since_previous_event=dict(same_spi_edges),
                spi_delta_since_previous_event={
                    k: dict(sorted(v.items())) for k, v in spi_delta_by_edge.items()
                },
                frame_clock_verified=False)


def collect(condition, count, interval):
    from obs_e7_reader import get_once
    path = Path(__file__).parent / 'measurements' / time.strftime(
        'e7-' + condition + '-%Y%m%d-%H%M%S.jsonl')
    rows = []
    with path.open('x', encoding='utf8') as f:
        print(path.name, flush=True)
        for i in range(count):
            start = time.monotonic()
            row = get_once()
            row['condition'] = condition
            row['sample_index'] = i
            rows.append(row)
            print(json.dumps(row), file=f, flush=True)
            if i + 1 < count:
                time.sleep(max(0, interval + (i % 7) * .002 - (time.monotonic() - start)))
    print(json.dumps(summarize(rows), indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('condition', choices=['idle', 'moving', 'lifted', 'uncontrolled'])
    parser.add_argument('--worker', action='store_true')
    parser.add_argument('--count', type=int, default=40)
    parser.add_argument('--interval', type=float, default=.21)
    args = parser.parse_args()
    if not 1 <= args.count <= 200 or not .05 <= args.interval <= 2:
        raise SystemExit('count must be 1..200 and interval 0.05..2 seconds')
    if args.worker:
        collect(args.condition, args.count, args.interval)
    else:
        # One wrapper deadline for the complete finite acquisition.
        deadline = 8 + args.count * (args.interval + .08)
        subprocess.run([sys.executable, '-B', __file__, args.condition, '--worker',
                        '--count', str(args.count), '--interval', str(args.interval)],
                       timeout=deadline, check=True)
