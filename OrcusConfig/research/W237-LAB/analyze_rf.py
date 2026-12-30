"""Analyze every evidence/rf-*.json without asserting on bad/partial samples.

W237 (schema 0x0232) main windows need >=40 s and >=80% activity coverage.
Historical W236/W235 samples stay in the legacy section. Bad samples are kept
in "invalid" with explicit reasons; nothing is deleted or silently promoted.
"""
from pathlib import Path
import json
import statistics
import time

LAB = Path(__file__).resolve().parent
M = 0xffffffff


def d32(now, prev):
    return (now - prev) & M


def clean(p):
    return {k: v for k, v in p.items() if k != 'raw'}


def phase_stats(values):
    values = [v for v in values if v is not None]
    if not values:
        return dict(samples=0, min=None, max=None, median=None)
    return dict(samples=len(values), min=min(values), max=max(values),
                median=statistics.median(values))


def segment(pa, pz):
    s = dict(t0=pa['t'], t1=pz['t'], seconds=round(pz['t'] - pa['t'], 4))
    for name in ('reads', 'decoded', 'errors', 'busy', 'miss', 'hit'):
        s[name] = d32(pz['page8'][name], pa['page8'][name])
    s['page7_reads'] = d32(pz['page7']['reads'], pa['page7']['reads'])
    s['refs'] = d32(pz['page7']['accepted'], pa['page7']['accepted'])
    n = s['hit'] + s['miss']
    s['hit_pct'] = s['hit'] * 100.0 / n if n else None
    s['activity_coverage_pct'] = n * 100.0 / s['reads'] if s['reads'] else None
    s['busy_pct'] = s['busy'] * 100.0 / s['reads'] if s['reads'] else None
    s['read_hz'] = s['reads'] / s['seconds'] if s['seconds'] > 0 else None
    s['page7_read_hz'] = (s['page7_reads'] / s['seconds']
                          if s['seconds'] > 0 else None)
    s['reference_coverage_pct'] = (4 * s['refs'] * 100.0 / s['page7_reads']
                                   if s['page7_reads'] else None)
    if 'retx' in pa['page7'] and 'retx' in pz['page7']:
        s['diag238'] = dict(retx=d32(pz['page7']['retx'], pa['page7']['retx']),
                            cadence=d32(pz['page7']['cadence'], pa['page7']['cadence']),
                            all_empty=d32(pz['page7']['all_empty'], pa['page7']['all_empty']),
                            residual=pz['page7']['residual'])
    s['phase7_end_us'] = pz['page7']['end_us']
    s['phase8_end_us'] = pz['page8']['end_us']
    s['u'] = pz['page8']['u']
    s['integral_q15'] = pz['page8']['integral_q15']
    s['modes'] = [pa['page8']['mode'], pz['page8']['mode']]
    s['srcs'] = [pa['page7']['src'], pz['page7']['src']]
    if 'page6' in pa and 'page6' in pz:
        s['page6'] = {k: d32(pz['page6'][k], pa['page6'][k])
                      for k in ('nonzero', 'valid_ref', 'cross', 'callbacks',
                                'qualified', 'long_gaps')}
    reasons = []
    if 3 not in s['modes'] or s['modes'] != [3, 3]:
        reasons.append('mode_not_3')
    if s['srcs'] != [2, 2]:
        reasons.append('src_not_rf')
    if s['errors']:
        reasons.append('errors')
    if s['decoded'] != s['reads']:
        reasons.append('decode_gap')
    if not s['reads']:
        reasons.append('no_reads')
    if s['reads'] and n < s['reads'] * .8:
        reasons.append('activity_coverage_lt_80pct')
    if s['page7_reads'] == 0:
        reasons.append('no_page7_progress')
    elif s['refs'] == 0:
        reasons.append('no_reference_progress')
    s['valid'] = not reasons
    s['invalid_reasons'] = reasons
    return s


def summarize_capture(doc):
    out = dict(format=doc.get('version'), schema=doc.get('schema'),
               started=doc.get('started'), capture_seconds=doc.get('seconds'),
               wait_motion=doc.get('wait_motion'),
               motion_detected=doc.get('motion_detected'),
               capture_anomalies=list(doc.get('anomalies', [])),
               warmup_samples=len(doc.get('warmup', [])))
    if 'initial8' in doc:
        out['initial8'] = clean(doc['initial8'])
    if 'initial7' in doc:
        out['initial7'] = clean(doc['initial7'])
    reasons = []
    if not doc.get('start') or not doc.get('end'):
        reasons.append('incomplete_capture')
        out['valid'] = False
        out['invalid_reasons'] = reasons
        return out
    a, z = doc['start'], doc['end']
    samples = doc.get('samples', [])
    pts = [a] + samples + [z]
    seconds = round(z['t'] - a['t'], 4)
    out['seconds'] = seconds
    for name in ('reads', 'decoded', 'errors', 'busy', 'miss', 'hit',
                 'overrun', 'watchdog'):
        out[name] = d32(z['page8'][name], a['page8'][name])
    out['page7_reads'] = d32(z['page7']['reads'], a['page7']['reads'])
    out['refs'] = d32(z['page7']['accepted'], a['page7']['accepted'])
    n = out['hit'] + out['miss']
    out['hit_pct'] = out['hit'] * 100.0 / n if n else None
    out['activity_coverage_pct'] = (n * 100.0 / out['reads']
                                    if out['reads'] else None)
    out['busy_pct'] = out['busy'] * 100.0 / out['reads'] if out['reads'] else None
    out['read_hz'] = out['reads'] / seconds if seconds > 0 else None
    out['page7_read_hz'] = (out['page7_reads'] / seconds
                            if seconds > 0 else None)
    out['reference_coverage_pct'] = (4 * out['refs'] * 100.0 / out['page7_reads']
                                     if out['page7_reads'] else None)
    if 'retx' in a['page7'] and 'retx' in z['page7']:
        out['diag238'] = dict(retx=d32(z['page7']['retx'], a['page7']['retx']),
                              cadence=d32(z['page7']['cadence'], a['page7']['cadence']),
                              all_empty=d32(z['page7']['all_empty'], a['page7']['all_empty']),
                              residual=z['page7']['residual'])
    modes = sorted({x['page8']['mode'] for x in pts} |
                   {x['mode'] for x in doc.get('phase_samples', [])})
    srcs = sorted({x['page7']['src'] for x in pts} |
                  {x['src'] for x in doc.get('phase_samples', [])})
    out['modes'] = modes
    out['srcs'] = srcs
    phases = [x['page7']['end_us'] for x in pts]
    out['phase7'] = phase_stats(phases)
    out['phase8'] = phase_stats([x['page8']['end_us'] for x in pts])
    phase_rows = doc.get('phase_samples', [])
    out['phase7_2s'] = phase_stats([x['phase'] for x in phase_rows])
    out['phase_sample_modes'] = sorted({x['mode'] for x in phase_rows})
    p6a, p6z = a.get('page6'), z.get('page6')
    out['page6'] = ({k: d32(p6z[k], p6a[k])
                     for k in ('nonzero', 'valid_ref', 'cross', 'callbacks',
                               'qualified', 'long_gaps')}
                    if p6a and p6z else None)
    out['start_state'] = dict(page8=clean(a['page8']), page7=clean(a['page7']),
                              page6=clean(a['page6']) if 'page6' in a else None)
    out['end_state'] = dict(page8=clean(z['page8']), page7=clean(z['page7']),
                            page6=clean(z['page6']) if 'page6' in z else None)
    out['segments'] = [segment(pa, pz) for pa, pz in zip(pts, pts[1:])]
    if out['schema'] not in ('0x232', '0x233', '0x234'):
        reasons.append('schema_not_w237_w238')
    if seconds < 40:
        reasons.append('duration_lt_40s')
    if modes != [3]:
        reasons.append('mode_not_3')
    if srcs != [2]:
        reasons.append('src_not_rf')
    if out['errors']:
        reasons.append('errors')
    if out['decoded'] != out['reads']:
        reasons.append('decode_gap')
    if out['reads'] and n < out['reads'] * .8:
        reasons.append('activity_coverage_lt_80pct')
    if out['refs'] == 0:
        reasons.append('no_reference_progress')
    if out['overrun']:
        reasons.append('overrun')
    if out['watchdog']:
        reasons.append('watchdog')
    if out['capture_anomalies']:
        reasons.append('capture_anomalies')
    out['valid'] = not reasons
    out['invalid_reasons'] = reasons
    return out


def summarize_legacy(log):
    if (not isinstance(log, list) or len(log) < 3 or
            not isinstance(log[0], dict) or 'config' not in log[0] or
            not isinstance(log[-1], dict) or 'final' not in log[-1]):
        return None
    rows = [x for x in log[1:-1] if isinstance(x, dict) and 't' in x]
    if len(rows) < 2:
        return None
    a, z = log[0]['config'], log[-1]['final']
    elapsed = rows[-1]['t'] - rows[0]['t']
    reads = d32(z[2], a[2])
    decoded = d32(z[10], a[10])
    miss = d32(z[5], a[5])
    hit = d32(z[6], a[6])
    frames = d32(rows[-1]['reads'], rows[0]['reads'])
    refs = d32(rows[-1]['accepted'], rows[0]['accepted'])
    phases = [r['phase'] for r in rows]
    n = hit + miss
    out = dict(schema=log[0].get('schema'), seconds=round(elapsed, 4),
               reads=reads, decoded=decoded, miss=miss, hit=hit,
               hit_pct=hit * 100.0 / n if n else None,
               activity_coverage_pct=n * 100.0 / reads if reads else None,
               errors=d32(z[3], a[3]), page7_reads=frames, refs=refs,
               reference_coverage_pct=(4 * refs * 100.0 / frames if frames
                                       else None),
               read_hz=frames / elapsed if elapsed > 0 else None,
               modes=sorted({r['mode'] for r in rows}),
               srcs=sorted({r['src'] for r in rows}),
               phase=phase_stats(phases))
    reasons = []
    if out['schema'] not in ('0x232', '0x233', '0x234'):
        reasons.append('schema_not_w237_w238')
    if out['modes'] != [3]:
        reasons.append('mode_not_3')
    if out['srcs'] != [2]:
        reasons.append('src_not_rf')
    if out['seconds'] < 40:
        reasons.append('duration_lt_40s')
    out['valid'] = not reasons
    out['invalid_reasons'] = reasons
    return out


def main(base=None):
    lab = Path(base) if base else LAB
    out = dict(generated=time.strftime('%Y-%m-%dT%H:%M:%S%z'),
               policy=dict(schema='0x0232/0x0233/0x0234', min_seconds=40,
                           min_activity_coverage_pct=80,
                           wireless_does_not_filter_on_accepted_reads=True),
               main={}, invalid={}, legacy={})
    for f in sorted((lab / 'evidence').glob('rf-*.json')):
        try:
            data = json.loads(f.read_text())
        except Exception as exc:
            out['invalid'][f.name] = dict(valid=False, format=None,
                                          invalid_reasons=['invalid_json'],
                                          error=repr(exc))
            continue
        if isinstance(data, dict) and str(data.get('version', '')).startswith('w237'):
            s = summarize_capture(data)
        elif isinstance(data, list):
            s = summarize_legacy(data)
            if s is None:
                out['invalid'][f.name] = dict(
                    valid=False, format='legacy-list',
                    invalid_reasons=['empty_or_incomplete_log'])
                continue
        else:
            out['invalid'][f.name] = dict(valid=False, format=type(data).__name__,
                                          invalid_reasons=['unknown_format'])
            continue
        schema = s.get('schema')
        if schema not in ('0x232', '0x233', '0x234') and 'invalid_reasons' in s:
            # historical W236/W235 windows are kept as baselines only
            s['legacy'] = True
            out['legacy'][f.name] = s
        elif s.get('valid'):
            out['main'][f.name] = s
        else:
            out['invalid'][f.name] = s
    (lab / 'rf-summary.json').write_text(
        json.dumps(out, indent=2, ensure_ascii=False))
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
