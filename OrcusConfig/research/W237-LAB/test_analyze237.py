"""Offline tests for analyze_rf.py: bad samples must be marked invalid, not asserted."""
import contextlib
import io
import json
import tempfile
from pathlib import Path
import analyze_rf as A


def snap(t, reads, hit, miss, decoded=None, errors=0, busy=0, overrun=0,
         watchdog=0, mode=3, src=2, p7=0, acc=0, phase=20, u=90):
    if decoded is None:
        decoded = reads
    return dict(t=t, schema='0x232',
                page8=dict(watchdog=watchdog, phase_us=20, base=90, merged=1,
                           gain=1, run_min=40, mode=mode, status=0x11,
                           reads=reads, errors=errors, busy=busy, miss=miss,
                           hit=hit, integral_q15=0, residue=0, u=u,
                           strong_run=0, boost=0, gap=0, weak=False, end_us=phase,
                           decoded=decoded, overrun=overrun, raw=[0] * 12),
                page7=dict(reads=p7, seq=0, src=src, pending=0, end_us=phase,
                           accepted=acc, raw=[0] * 12),
                page6=dict(nonzero=hit, valid_ref=acc, cross=0, callbacks=reads,
                           qualified=0, long_gaps=0, raw=[0] * 12))


def capture(seconds=43.0, mode=3, src=2, errors=0, decode_delta=0,
            coverage=1.0, refs=True):
    n = int(seconds * 8000)
    active = int(n * coverage)
    hit = int(active * 0.999)
    miss = active - hit
    start = snap(0, 0, 0, 0, decoded=0, p7=0, acc=0, mode=mode, src=src)
    samples = []
    for k in range(1, 9):
        t = k * 5.0
        r = int(t * 8000)
        a = int(r * coverage)
        h = int(a * 0.999)
        samples.append(snap(t, r, h, a - h, decoded=r, mode=mode, src=src,
                            p7=r, acc=r // 4 if refs else 0))
    end = snap(seconds, n, hit, miss, decoded=n - decode_delta, errors=errors,
               mode=mode, src=src, p7=n, acc=n // 4 if refs else 0)
    return dict(version='w237-rf-capture-1', schema='0x232', started='test',
                seconds=seconds, wait_motion=20, motion_detected=True,
                warmup=[], phase_samples=[dict(t=2, mode=mode, reads=1, errors=0,
                                               seq=0, src=src, pending=0, phase=20,
                                               accepted=0)],
                start=start, samples=samples, end=end, anomalies=[])


def main():
    s = A.summarize_capture(capture())
    assert s['valid'] and s['invalid_reasons'] == []
    assert abs(s['hit_pct'] - 99.9) < 1e-6
    assert s['activity_coverage_pct'] == 100.0
    assert abs(s['reference_coverage_pct'] - 100.0) < 1e-6
    assert all(x['valid'] for x in s['segments'])
    assert len(s['segments']) == 9

    for kwargs, reason in (
            (dict(seconds=4), 'duration_lt_40s'),
            (dict(mode=1), 'mode_not_3'),
            (dict(src=1), 'src_not_rf'),
            (dict(errors=1), 'errors'),
            (dict(decode_delta=1), 'decode_gap'),
            (dict(coverage=0.5), 'activity_coverage_lt_80pct'),
            (dict(refs=False), 'no_reference_progress')):
        bad = A.summarize_capture(capture(**kwargs))
        assert not bad['valid'] and reason in bad['invalid_reasons'], (kwargs, bad['invalid_reasons'])

    low = A.summarize_capture(capture(coverage=0.5))
    assert abs(low['hit_pct'] - 99.9) < 1e-6
    assert low['activity_coverage_pct'] == 50.0

    anom = capture()
    anom['anomalies'] = ['test']
    assert 'capture_anomalies' in A.summarize_capture(anom)['invalid_reasons']
    assert A.summarize_capture(dict(version='w237-rf-capture-1', schema='0x232'))['invalid_reasons'] == ['incomplete_capture']
    assert A.summarize_legacy([]) is None

    with tempfile.TemporaryDirectory() as td:
        ev = Path(td) / 'evidence'
        ev.mkdir()
        (ev / 'rf-good.json').write_text(json.dumps(capture()))
        (ev / 'rf-short.json').write_text(json.dumps(capture(seconds=4)))
        (ev / 'rf-empty.json').write_text('[]')
        cfg = [0] * 12
        fin = [0] * 12
        fin[2] = 344000; fin[5] = 1000; fin[6] = 343000; fin[10] = 344000
        log = [dict(schema='0x231', config=cfg),
               dict(t=0.0, mode=3, reads=0, errors=0, src=2, seq=0, phase=20, accepted=0, raw=[0] * 12),
               dict(t=43.0, mode=3, reads=344000, errors=0, src=2, seq=0, phase=20, accepted=86000, raw=[0] * 12),
               dict(final=fin)]
        (ev / 'rf-legacy.json').write_text(json.dumps(log))
        with contextlib.redirect_stdout(io.StringIO()):
            A.main(td)
        out = json.loads((Path(td) / 'rf-summary.json').read_text())
        assert set(out['main']) == {'rf-good.json'}
        assert set(out['invalid']) == {'rf-short.json', 'rf-empty.json'}
        assert set(out['legacy']) == {'rf-legacy.json'}
        assert 'duration_lt_40s' in out['invalid']['rf-short.json']['invalid_reasons']
        assert 'empty_or_incomplete_log' in out['invalid']['rf-empty.json']['invalid_reasons']
    print('PASS analyze_rf invalid marking, segmentation and legacy isolation')


if __name__ == '__main__':
    main()
