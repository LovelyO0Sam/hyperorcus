"""Read-only W253 (0x0241) lock-quality sampler. No SET, no arm, no stop.

Usage:
  python -B probe253.py info                        # one-shot page 8
  python -B probe253.py lock --seconds 60           # wired sampling window
  python -B probe253.py lock --seconds 60 --receiver
  python -B probe253.py lock --seconds 60 --out lock.json

The mouse must already be armed (mode 3) with adaptive frame sync enabled;
otherwise the direction counters stay zero and the window reports that fact.
Page 8 words (W252/W253 adaptive layout): w4 late votes, w7 early votes,
w8 scheduled U / center U / raw markers, w10 decoded, w3 accepted references,
w9 seq/src/pending/END.  The probe only GETs page 8, so it works on the same
paths the driver uses (wired 37B0:0042 MI_02, relayed 37B0:0036 target 2).
"""
import argparse
import ctypes
import json
import secrets
import statistics
import struct
import sys
import time
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))
import w167_diag as w

SCHEMA = 0x0241


def frame(page, nonce, receiver):
    q = bytearray(w.request(nonce, False, page))
    if receiver:
        q[3] = 2
    return bytes(q)


def decode(a, nonce, receiver, expected=SCHEMA):
    if len(a) not in (64, 65):
        return None
    # Relay replies follow the rf237 layout: status at a[1] (2 ok / 163
    # rejected), target echo at a[3], length a[4], schema a[15], words a[17].
    if receiver:
        if len(a) != 65 or a[3] != 2 or a[1] not in (2, 161, 160, 163):
            return None
        if a[6] != 0x96 or a[8] != 0x7a or struct.unpack_from('<I', a, 9)[0] != nonce:
            return None
        want = frame(8, nonce, receiver)
        if a[13] != want[13] or a[14] != want[14]:
            return None
        if a[1] == 163:
            raise RuntimeError('relay rejected (163)')
        if a[4] != 58:
            return None
        schema = struct.unpack_from('<H', a, 15)[0]
        if schema != expected:
            raise RuntimeError('device schema is 0x%04x, expected 0x%04x' % (schema, expected))
        return struct.unpack_from('<12I', a, 17)
    # Wired replies may arrive with or without the leading report-id byte,
    # so try both offsets like w167_diag.decode.
    for s in range(len(a) - 63):
        if a[s] not in (0xa0, 0xa1, 0xa3):
            continue
        if a[s + 5] != 0x96 or a[s + 7] != 0x7a:
            continue
        if struct.unpack_from('<I', a, s + 8)[0] != nonce:
            continue
        want = frame(8, nonce, receiver)
        if a[s + 12] != want[13] or a[s + 13] != want[14]:
            continue
        if a[s] == 0xa3:
            raise RuntimeError('GET rejected (0xa3)')
        if a[s + 3] != 58:
            return None  # unrelated reply, keep polling
        schema = struct.unpack_from('<H', a, s + 14)[0]
        if schema != expected:
            raise RuntimeError('device schema is 0x%04x, expected 0x%04x' % (schema, expected))
        return struct.unpack_from('<12I', a, s + 16)
    return None


def read_page8(h, receiver, expected=SCHEMA):
    nonce = secrets.randbits(32) | 1
    q = frame(8, nonce, receiver)
    last = None
    for i in range(32):
        if i in (0, 12) and not w.hid.HidD_SetFeature(h, q, 65):
            raise IOError('SetFeature')
        time.sleep(.025)
        a = ctypes.create_string_buffer(65)
        if not w.hid.HidD_GetFeature(h, a, 65):
            raise IOError('GetFeature')
        r = decode(a.raw, nonce, receiver, expected)
        if r:
            return r
        last = bytes(a.raw)
    raise TimeoutError('page 8%s' % ((' last=' + last[:14].hex()) if last else ''))


def parse8(words):
    period = words[0] >> 16 & 255
    return dict(gate=bool(words[0] & 0x8000), phase=words[0] >> 8 & 127, period=period & 127,
                adaptive=bool(period & 128), gain=words[0] >> 24 & 7,
                run=(words[0] >> 24 & 248) or 40, mode=words[1] & 255,
                status=words[1] >> 24 & 255, reads=words[2], accepted=words[3],
                late=words[4], miss=words[5], hit=words[6], early=words[7],
                scheduled=words[8] & 255, center=words[8] >> 8 & 255,
                seq=words[9] & 255, src=words[9] >> 8 & 255,
                pending=words[9] >> 16 & 255, end_us=words[9] >> 24,
                decoded=words[10], legacy=words[11] & 0xffff, raw=list(words))


def delta(now, prev, key):
    d = (now[key] - prev[key]) & 0xffffffff
    reset = d > 0x7fffffff
    return (0 if reset else d), reset


def window(prev, now):
    out = {}
    for key in ('reads', 'early', 'late', 'decoded', 'accepted'):
        out[key], reset = delta(now, prev, key)
        out[key + '_reset'] = reset
    votes = out['early'] + out['late']
    out['valid'] = (not any(out[k + '_reset'] for k in
                    ('reads', 'early', 'late', 'decoded', 'accepted'))
                    and votes <= out['reads'] and out['accepted'] <= out['reads']
                    and all(prev.get(k) == now.get(k) for k in
                            ('phase','period','adaptive','gain','run','mode','legacy')))
    out['votes'] = votes
    out['unjudged'] = max(0, out['reads'] - votes)
    out['coverage'] = votes / out['reads'] if out['reads'] and out['valid'] else None
    out['src'] = now.get('src')
    out['target'] = now.get('phase')
    if 'phase' in now and now['end_us'] < 125 and out['accepted']:
        out['end_error_us'] = (now['end_us'] - now['phase'] + 62) % 125 - 62
    out['end_us'] = now['end_us']
    out['scheduled'] = now['scheduled']
    out['center'] = now['center']
    return out


def summarize(rows, adaptive, mode):
    valid = [r for r in rows if r.get('valid', True)]
    invalid = len(rows) - len(valid)
    reads = sum(r['reads'] for r in valid)
    votes = sum(r['votes'] for r in valid)
    resets = sum(any(r[k + '_reset'] for k in ('reads', 'early', 'late')) for r in rows)
    ends = [r['end_us'] for r in valid if r['end_us'] < 125]
    errors = [r['end_error_us'] for r in valid if 'end_error_us' in r]
    # Median on a 125 us circle must unwrap near the selected phase.
    # Otherwise END readings [124, 0] falsely report 62 us.
    targets = {r.get('target') for r in valid}
    end_median = statistics.median(ends) if ends else None
    if len(targets) == 1 and None not in targets:
        end_median = (targets.pop() + statistics.median(errors)) % 125 if errors else None
    centers = sorted({r['center'] for r in valid})
    scheduled = sorted({r['scheduled'] for r in valid})
    summary = dict(rows=len(rows), invalid_windows=invalid, reads=reads, votes=votes,
                   accepted=sum(r['accepted'] for r in valid),
                   end_error_median_us=statistics.median(errors) if errors else None,
                   coverage=votes / reads if reads else None,
                   unjudged=reads - votes if reads >= votes else None,
                   counter_resets=resets,
                   end_median_us=end_median,
                   centers=centers, scheduled=scheduled,
                   adaptive=adaptive, mode=mode)
    if invalid:
        summary['note'] = 'counter or configuration discontinuity; excluded %d windows' % invalid
    elif not adaptive:
        summary['note'] = 'adaptive frame sync is OFF; direction counters stay zero'
    elif mode != 3:
        summary['note'] = 'mouse is not armed (mode %d); votes accumulate only while armed' % mode
    elif not reads:
        summary['note'] = 'no reads observed; move the mouse'
    elif not summary['accepted']:
        summary['note'] = 'no accepted timing reference; marker coverage alone cannot confirm sync'
    elif votes == 0:
        summary['note'] = 'armed and adaptive but zero valid votes; check marker reads'
    else:
        summary['note'] = ('coverage %.1f%% over %d reads' % (100.0 * votes / reads, reads))
    return summary


def lock(args, expected=SCHEMA):
    receiver = args.receiver
    paths = w.find_mouse(receiver=receiver)
    if len(paths) != 1:
        raise RuntimeError('expected exactly 1 %s interface, found %d'
                           % ('receiver (37B0:0036)' if receiver else 'wired (37B0:0042 MI_02)', len(paths)))
    h = w.k32.CreateFileW(paths[0], 0, 3, None, 3, 0, None)
    if h == w.INVALID:
        raise RuntimeError('cannot open HID interface')
    try:
        first = parse8(read_page8(h, receiver, expected))
        print(f'schema 0x{expected:04x}  mode %d  adaptive %s  phase %d us  U %d  center %d  gain %d  run %d'
              % (first['mode'], first['adaptive'], first['phase'], first['scheduled'],
                 first['center'], first['gain'], first['run']))
        rows = []
        prev = first
        t0 = time.monotonic()
        deadline = t0 + args.seconds
        while time.monotonic() < deadline:
            time.sleep(args.interval)
            now = parse8(read_page8(h, receiver, expected))
            row = window(prev, now)
            if 0x0244<=expected<=0x024e and now['adaptive']:
                skips=((now['raw'][8]>>16)-(prev['raw'][8]>>16))&65535
                row['deadline_skips']=skips
                if skips>row['reads']+1 or row['reads']>=65536:
                    row.update(valid=False, coverage=None)
            if row['accepted'] and row['src'] != (2 if receiver else 1):
                row.update(valid=False, coverage=None)
            row['t'] = round(time.monotonic() - t0, 3)
            rows.append(row)
            prev = now
            print('%6.1fs  reads %6d  early %5d  late %5d  unjudged %5d  center %2d  U %2d  END %3d%s'
                  % (row['t'], row['reads'], row['early'], row['late'], row['unjudged'],
                     row['center'], row['scheduled'], row['end_us'],
                     '  [invalid window]' if not row['valid'] else ''))
        final = prev
        summary = summarize(rows, first['adaptive'], final['mode'])
        if 0x0244<=expected<=0x024e and first['adaptive']:
            summary['deadline_skips']=sum(r.get('deadline_skips',0) for r in rows if r['valid'])
        print('SUMMARY', json.dumps(summary, ensure_ascii=False))
        doc = dict(schema=expected, seconds=args.seconds, interval=args.interval,
                   receiver=receiver, summary=summary, rows=rows,
                   start=first, final=final)
        if args.out:
            Path(args.out).write_text(json.dumps(doc, indent=2), encoding='utf-8')
            print('saved', args.out)
        return doc
    finally:
        w.k32.CloseHandle(h)


def info(expected=SCHEMA):
    paths = w.find_mouse()
    if len(paths) != 1:
        raise RuntimeError('expected 1 wired ORCUS interface, found %d' % len(paths))
    h = w.k32.CreateFileW(paths[0], 0, 3, None, 3, 0, None)
    if h == w.INVALID:
        raise RuntimeError('cannot open wired HID interface')
    try:
        words = read_page8(h, False, expected)
        print(json.dumps(parse8(words), indent=1, ensure_ascii=False))
        return words
    finally:
        w.k32.CloseHandle(h)


def main(expected=SCHEMA):
    ap = argparse.ArgumentParser(description=f'0x{expected:04x} read-only lock-quality sampler')
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('info')
    p = sub.add_parser('lock')
    p.add_argument('--seconds', type=float, default=60.0)
    p.add_argument('--interval', type=float, default=1.0)
    p.add_argument('--receiver', action='store_true', help='sample through the Crystal receiver relay')
    p.add_argument('--out', default=None)
    args = ap.parse_args()
    if args.cmd == 'info':
        info(expected)
    else:
        lock(args, expected)


if __name__ == '__main__':
    main()
