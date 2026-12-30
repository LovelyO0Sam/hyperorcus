"""Offline, identity-correlated wired/wireless trace analysis for ORCUS.

Input times MUST be externally synchronized onto a common calibrated clock.
The analyst must establish sample identity, not infer it from proximity.
No HID/device access; no automatic firmware changes.
"""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
import json
import math
from phase_trace import summary

WIRED_CHAIN = ('spi_start', 'spi_end', 'usb_submit', 'usb_report')
WIRELESS_CHAIN = ('spi_start', 'spi_end', 'rf_tx', 'rf_rx', 'usb_submit', 'usb_report')
OPTIONAL_STAGES = ('frame', 'decode')


def _int(value, label):
    try:
        n = int(value)
    except (ValueError, TypeError):
        raise ValueError(f'Invalid {label}: {value!r}') from None
    if n < 0:
        raise ValueError(f'Negative {label}: {n}')
    return n


def _optional_int(row, key):
    value = row.get(key, '')
    return _int(value, key) if value not in ('', None) else None


def analyze(rows, transport, *, common_clock=False, sof_period_us=125.0):
    """Measure a proven one-to-one sample path; do not guess missing IDs.

    Each sample is identified by (epoch, sample_id). Use a new epoch for every
    reset / sequence wrap unless IDs have already been unwrapped. Multiple
    copies of a stage (retries/coalescing) are ambiguous, not averaged.

    target_slot is optional and must identify the intended USB microframe from
    the actual schedule. The observed slot is derived only when adjacent
    numbered SOF markers are present and their period agrees with the capture.
    A slot difference is schedule lateness, not proof of a packet drop.
    """
    if not common_clock:
        raise ValueError('Confirm a calibrated common clock before comparing stages')
    if transport not in ('wired', 'wireless'):
        raise ValueError('Expected wired or wireless')
    if not math.isfinite(sof_period_us) or sof_period_us <= 0:
        raise ValueError('Expected a positive finite SOF period')
    chain = WIRED_CHAIN if transport == 'wired' else WIRELESS_CHAIN
    order = ('frame', 'spi_start', 'spi_end', 'decode', *chain[2:])
    events = set(order)
    samples = defaultdict(lambda: defaultdict(list))
    targets = defaultdict(set)
    clock = {}
    refs = defaultdict(list)
    last = {}
    for row in rows:
        event = row['event']
        epoch = row.get('epoch', '').strip()
        clock_id = row.get('clock_id', '').strip()
        t = float(row['time_us'])
        if not (epoch and clock_id and math.isfinite(t)):
            raise ValueError(f'Invalid timestamp, epoch or clock ID: {row}')
        if clock.setdefault(epoch, clock_id) != clock_id:
            raise ValueError(f'Multiple clock IDs in epoch {epoch}; align externally first')
        if t < last.get(epoch, -math.inf):
            raise ValueError(f'Out-of-order time in epoch {epoch}')
        last[epoch] = t
        if event == 'sof':
            slot = _int(row.get('slot'), 'SOF slot')
            if refs[epoch] and (slot <= refs[epoch][-1][0] or t <= refs[epoch][-1][1]):
                raise ValueError(f'SOF slot/time not strictly increasing in {epoch}; unwrap or start a new epoch')
            refs[epoch].append((slot, t))
            continue
        if event not in events:
            raise ValueError(f'Unknown {transport} event: {event}')
        identity = row.get('sample_id', '').strip()
        if not identity:
            raise ValueError(f'Sample event {event} has no proven identity')
        key = epoch, identity
        samples[key][event].append(t)
        target = _optional_int(row, 'target_slot')
        if target is not None:
            targets[key].add(target)
    if not samples:
        raise ValueError('No identified sample events')

    ref_by_slot = {e:dict(items) for e,items in refs.items()}
    ref_times = {e:[t for _,t in items] for e,items in refs.items()}
    def containing_slot(epoch, t):
        items = refs.get(epoch, ())
        i = bisect_right(ref_times.get(epoch, ()), t)-1
        if i < 0 or i+1 >= len(items):
            return None
        a, b = items[i], items[i+1]
        if b[0] != a[0]+1 or abs((b[1]-a[1])-sof_period_us) > sof_period_us*.1:
            return None
        return a[0]

    durations = defaultdict(list)
    outcomes = Counter()
    missing = Counter()
    duplicates = Counter()
    target_stats = Counter()
    slot_delta = []
    excluded = []
    for key, raw in samples.items():
        absent = [stage for stage in chain if stage not in raw]
        repeated = [stage for stage, ts in raw.items() if len(ts) > 1]
        missing.update(absent)
        duplicates.update(repeated)
        reason = None
        if repeated or len(targets[key]) > 1:
            reason = 'ambiguous'
        elif absent:
            reason = 'incomplete'
        else:
            ts = {stage: hits[0] for stage, hits in raw.items()}
            chronological = [ts[s] for s in order if s in ts]
            if any(b < a for a,b in zip(chronological, chronological[1:])):
                reason = 'misordered'
        if reason is not None:
            outcomes[reason] += 1
            excluded.append(dict(epoch=key[0], sample_id=key[1], reason=reason,
                                 missing=absent, repeated=repeated))
            continue

        outcomes['complete'] += 1
        epoch, _ = key
        ts = {stage: hits[0] for stage, hits in raw.items()}
        legs = list(zip(chain, chain[1:])) + [('spi_start', 'usb_report')]
        if 'decode' in ts:
            legs += [('spi_end','decode')]
        if 'frame' in ts:
            legs += [('frame','spi_start'),('frame','usb_report')]
        for a,b in legs:
            durations[f'{a}_to_{b}'].append(ts[b]-ts[a])

        target = next(iter(targets[key])) if targets[key] else None
        if target is None:
            target_stats['target_unknown'] += 1
            continue
        target_time = ref_by_slot.get(epoch, {}).get(target)
        if target_time is None:
            target_stats['target_not_observed'] += 1
            continue
        for stage in ('spi_start', 'rf_rx', 'usb_submit'):
            if stage in ts:
                # >0 precedes SOF, <0 follows SOF. Actual IN token may be
                # later in the microframe, so this is not the IN deadline.
                durations[f'{stage}_before_target_sof'].append(target_time-ts[stage])
        actual = containing_slot(epoch, ts['usb_report'])
        if actual is None:
            target_stats['actual_slot_unknown'] += 1
            continue
        delta = actual-target
        slot_delta.append(delta)
        target_stats['matched_target' if delta == 0 else 'after_target' if delta > 0 else 'before_target'] += 1

    return dict(transport=transport, common_clock_required=True,
                sample_count=len(samples), outcomes=dict(outcomes),
                missing_required_stages=dict(missing), repeated_stages=dict(duplicates),
                excluded=excluded, complete_fraction=outcomes['complete']/len(samples),
                durations_us={k:summary(v) for k,v in durations.items()},
                target_slot_outcomes=dict(target_stats),
                slot_delta_histogram={str(k):v for k,v in sorted(Counter(slot_delta).items())})


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('trace')
    ap.add_argument('--transport', choices=('wired','wireless'), required=True)
    ap.add_argument('--common-clock', action='store_true',
                    help='confirm an externally calibrated, common capture timebase')
    ap.add_argument('--sof-period-us', type=float, default=125.0,
                    help='raw USB high-speed microframe: 125us; FS frame: 1000us')
    args = ap.parse_args()
    with open(args.trace, encoding='utf-8-sig', newline='') as f:
        print(json.dumps(analyze(csv.DictReader(f), args.transport,
                                 common_clock=args.common_clock,
                                 sof_period_us=args.sof_period_us), indent=2))


if __name__ == '__main__':
    main()
