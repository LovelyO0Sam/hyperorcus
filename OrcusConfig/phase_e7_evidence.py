"""Reproduce the real E7 evidence counts from local JSONL files."""
from collections import Counter, defaultdict
import argparse
import glob
import json
from pathlib import Path

from phase_e7_series import summarize


def analyze(paths):
    result = {}
    total = Counter()
    for path in paths:
        rows = [json.loads(line) for line in Path(path).read_text(encoding='utf-8-sig').splitlines() if line]
        summary = summarize(rows)
        transitions = Counter()
        spi_unchanged = Counter()
        by_edge_delta = defaultdict(Counter)
        predicted_exact = predicted_within_one = 0
        events_total = internal_increments = 0
        for row in rows:
            obs = row['observation']
            if not obs['valid']:
                continue
            ev = obs['events']
            events_total += len(ev)
            internal = sum((b['spi_low'] - a['spi_low']) & 255 for a, b in zip(ev, ev[1:]))
            internal_increments += internal
            for a, b in zip(ev, ev[1:]):
                dt = b['elapsed_ticks'] - a['elapsed_ticks']
                ds = (b['spi_low'] - a['spi_low']) & 255
                kind = 'fall_to_rise' if b['level'] else 'rise_to_fall'
                transitions[kind] += 1
                by_edge_delta[kind][str(ds)] += 1
                if ds == 0:
                    spi_unchanged[kind] += 1
                # Comparison only: the counter is a launch count, not a frame id.
                predicted = max(1, round(dt / 125))
                predicted_exact += ds == predicted
                predicted_within_one += abs(ds - predicted) <= 1
        if events_total:
            total['events'] += events_total
            total['internal_increments'] += internal_increments
            total['pairs'] += sum(transitions.values())
            total['predicted_exact'] += predicted_exact
            total['predicted_within_one'] += predicted_within_one
        result[Path(path).name] = dict(
            summary=summary, adjacent_pairs=dict(transitions),
            spi_unchanged_since_previous_event=dict(spi_unchanged),
            spi_delta_by_transition={k: dict(sorted(v.items())) for k, v in by_edge_delta.items()},
            events_total=events_total, internal_spi_increments=internal_increments,
            counter_delta_matches_125us_read_rate=dict(exact=predicted_exact, within_one=predicted_within_one),
        )
    return dict(files=result, all_movement_files_unadjusted_aggregate=dict(total),
                frame_clock_verified=False,
                interpretation='Within-window edge/counter association only; GRTC origins are independent across windows. '
                               'The movement aggregate mixes 16k-cal, 20k and 8k timing files; use per-file rows and '
                               'measurements/e7-rate-comparison.json for the timing comparison.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--output')
    ap.add_argument('--files', nargs='*')
    a = ap.parse_args()
    files = a.files or sorted(glob.glob(str(Path(__file__).parent / 'measurements' / 'e7-*-*.jsonl')))
    out = analyze(files)
    text = json.dumps(out, indent=2)
    if a.output:
        Path(a.output).write_text(text + '\n', encoding='utf8')
    print(text)
