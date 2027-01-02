"""Read-only R1 relay telemetry. No configuration writes.

Usage:
  python -B rf237.py 4                     # quick read-only probe (pages 8/7)
  python -B rf237.py 43 --wait-motion 20   # motion-triggered window, 5 s snapshots

Only GET pages 8, 7 and (for segment diagnostics) 6 with target=2 are sent.
"""
import argparse
import ctypes
import json
import secrets
import struct
import sys
import time
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))
import w167_diag as w


def request(page, nonce):
    assert page in (4, 6, 7, 8) and nonce & 1
    q = bytearray(w.request(nonce, False, page))
    q[3] = 2
    return bytes(q)


def parse(a, q):
    if len(a) != 65 or a[1] not in (2, 161, 160, 163) or a[3] != 2 or a[5:15] != q[5:15]:
        return
    if a[1] == 163:
        raise RuntimeError('relay rejected')
    if a[4] != 58:
        return
    schema = struct.unpack_from('<H', a, 15)[0]
    if not 0x230 <= schema <= 0x251:
        raise RuntimeError(hex(schema))
    return schema, struct.unpack_from('<12I', a, 17)


def read(h, page):
    q = request(page, secrets.randbits(32) | 1)
    last = None
    for i in range(32):
        if i in (0, 12) and not w.hid.HidD_SetFeature(h, q, 65):
            raise IOError('SetFeature')
        time.sleep(.025)
        a = ctypes.create_string_buffer(65)
        if not w.hid.HidD_GetFeature(h, a, 65):
            raise IOError('GetFeature')
        r = parse(a.raw, q)
        if r:
            return r
        last = bytes(a.raw)
    detail = (' last=' + last[:12].hex()) if last else ''
    raise TimeoutError('relay page %d%s' % (page, detail))


def _s16(v):
    v &= 0xffff
    return v - 0x10000 if v & 0x8000 else v


def _s32(v):
    v &= 0xffffffff
    return v - 0x100000000 if v & 0x80000000 else v


def parse8(w):
    return dict(watchdog=w[0] & 255, phase_us=w[0] >> 8 & 255, base=w[0] >> 16 & 255,
                merged=w[0] >> 24 & 255, gain=w[0] >> 24 & 7,
                run_min=(w[0] >> 24 & 248) or 40, mode=w[1] & 255,
                status=w[1] >> 24 & 255, reads=w[2], errors=w[3], busy=w[4],
                miss=w[5], hit=w[6], integral_q15=_s16(w[7]),
                residue=w[7] >> 16 & 0xffff, u=w[8] & 255,
                strong_run=w[8] >> 8 & 255, boost=w[8] >> 16 & 255,
                gap=w[8] >> 24 & 255, weak=(w[8] >> 24) == 255,
                end_us=w[9] >> 24, decoded=w[10], overrun=w[11] >> 8 & 255,
                raw=list(w))


def parse8_240(w):
    """W240 page 8: w3 is accepted references and w11 is the legacy word.

    w2/w4..w10 keep the W239 hardware layout. Page 7 is gone in W240, so the
    old error counter at w3 and the overrun byte at w11 are not available.
    """
    r = parse8(w)
    r.update(errors=None, accepted=w[3], overrun=None,
             legacy=w[11] & 0xffff, legacy_flags=w[11] & 0xff,
             high_dpi=(w[11] >> 8) & 0xff, raw=list(w))
    return r


def parse7(w, w238=False, w239=False):
    out = dict(reads=w[1], seq=w[5] & 255, src=w[5] >> 8 & 255,
               pending=w[5] >> 16 & 255, end_us=w[5] >> 24,
               accepted=w[8], raw=list(w))
    if w238:
        out.update(retx=w[0], cadence=w[2], all_empty=w[6],
                   residual=_s32(w[7]))
    if w239:
        out.update(legacy=w[9] & 0xffff)
    return out


def parse6(w):
    return dict(nonzero=w[3], valid_ref=w[5], cross=w[6], callbacks=w[8],
                qualified=w[10], long_gaps=w[11], raw=list(w))


def diff32(now, prev):
    return (now - prev) & 0xffffffff


def snapshot(h, start):
    s8, w8 = read(h, 8)
    s7, w7 = read(h, 7)
    out = dict(t=round(time.monotonic() - start, 4), schema=hex(s8),
               page8=parse8(w8), page7=parse7(w7, s8 == 0x233, s8 == 0x234))
    if s7 != s8:
        out['schema_mismatch'] = hex(s7)
    try:
        s6, w6 = read(h, 6)
        if s6 == s8:
            out['page6'] = parse6(w6)
        else:
            out['page6_schema'] = hex(s6)
    except Exception as exc:  # diagnostics only; keep the main evidence
        out['page6_error'] = repr(exc)
    return out


def run(seconds, out=None):
    """Original quick probe: one page 8 snapshot, page 7 every 2 s, final page 8."""
    paths = w.find_mouse(True)
    print('wired', len(w.find_mouse()), 'receiver', len(paths), flush=True)
    if len(paths) != 1:
        raise RuntimeError('expected one receiver')
    h = w.k32.CreateFileW(paths[0], 0, 3, None, 3, 0, None)
    if h == w.INVALID:
        raise IOError('open')
    log = []
    path = out or LAB / 'evidence' / time.strftime('rf-%Y%m%d-%H%M%S.json')
    try:
        schema, c = read(h, 8)
        log.append(dict(schema=hex(schema), config=c))
        base_mode = parse8(c)['mode']
        print(hex(schema), c, flush=True)
        start = time.monotonic()
        while True:
            # W240 dropped page 7: its quick probe logs page 8 only.
            s, v = read(h, 8 if schema >= 0x235 else 7)
            assert s == schema
            t = time.monotonic() - start
            if schema >= 0x235:
                p8 = parse8_240(v)
                if schema>=0x238:
                    p8.update(gate=bool(v[0]&0x8000),phase_us=(v[0]>>8)&127,releases=v[7])
                r = dict(t=round(t, 4), mode=p8['mode'], reads=p8['reads'],
                         seq=v[9] & 255, src=v[9] >> 8 & 255,
                         pending=v[9] >> 16 & 255, phase=v[9] >> 24,
                         accepted=p8['accepted'], hit=p8['hit'], miss=p8['miss'],
                         legacy=p8['legacy'], high_dpi=p8['high_dpi'], raw=v)
                if schema>=0x238:
                    r.update(gate=p8['gate'],target=p8['phase_us'])
                    if schema>=0x240 and v[0]&0x800000:
                        r.update(adaptive=True,early=v[7],late=v[4],u=v[8]&255,
                                 center=(v[8]>>8)&255,markers=[v[8]>>16&255,v[8]>>24],decoded=v[10])
                        if schema>=0x244:
                            r.pop("markers")
                            r["deadline_skips"]=v[8]>>16
                    elif schema>=0x23f:
                        r.update(adaptive=bool(v[0]&0x800000),releases=v[7],
                                 scheduled=v[8]&255,free_reads=v[4],decoded=v[10])
                    elif schema>=0x239 and v[0]&0x800000:
                        r.update(adaptive=True,pauses=v[7],window_us=v[8]&255,
                                 search_held=bool(v[8]&0xff0000),base=v[0]>>16&127)
                        if schema in (0x23b,0x23c,0x23d,0x23e,0x23f,0x240,0x241,0x242,0x243,0x244):
                            r.update(fallback_us=v[8]>>24,hold_runs=(v[8]>>16)&255)
                    else:
                        r.update(releases=v[7])
            else:
                p7 = parse7(v, schema == 0x233)
                r = dict(t=round(t, 4), mode=(base_mode if schema == 0x233 else v[0] & 255),
                         reads=v[1], src=v[5] >> 8 & 255, seq=v[5] & 255,
                         phase=v[5] >> 24, accepted=v[8], raw=v)
                if schema == 0x233:
                    r.update(retx=v[0], cadence=v[2], all_empty=v[6],
                             residual=p7['residual'], errors=0)
                else:
                    r['errors'] = v[2]
            log.append(r)
            print({k: x for k, x in r.items() if k != 'raw'}, flush=True)
            if t >= seconds:
                break
            time.sleep(min(2, seconds - t))
        log.append(dict(final=read(h, 8)[1]))
    finally:
        w.k32.CloseHandle(h)
        path.write_text(json.dumps(log, indent=2))


def capture(seconds, wait=0, out=None):
    """Motion-triggered window with full page 8/7/6 snapshots every ~5 s."""
    paths = w.find_mouse(True)
    print('wired', len(w.find_mouse()), 'receiver', len(paths), flush=True)
    if len(paths) != 1:
        raise RuntimeError('expected one receiver')
    h = w.k32.CreateFileW(paths[0], 0, 3, None, 3, 0, None)
    if h == w.INVALID:
        raise IOError('open')
    path = out or LAB / 'evidence' / time.strftime('rf-%Y%m%d-%H%M%S.json')
    doc = dict(version='w237-rf-capture-1',
               started=time.strftime('%Y-%m-%dT%H:%M:%S%z'),
               seconds=seconds, wait_motion=wait, warmup=[], phase_samples=[],
               samples=[], anomalies=[])
    start = time.monotonic()
    try:
        schema, c = read(h, 8)
        doc['schema'] = hex(schema)
        doc['initial8'] = parse8(c)
        print(hex(schema), 'mode', parse8(c)['mode'], 'w0', hex(c[0]), flush=True)
        if schema != 0x232:
            raise RuntimeError('need W237 schema 0x0232, got ' + hex(schema))
        s7, c7 = read(h, 7)
        if s7 != schema:
            raise RuntimeError('page7 schema mismatch')
        doc['initial7'] = parse7(c7, schema == 0x233, schema == 0x234)
        if parse8(c)['mode'] != 3:
            raise RuntimeError('W237 mode %d, not 3; capture refused' % parse8(c)['mode'])
        if wait:
            print('move the mouse now; waiting up to %d s for motion' % wait, flush=True)
            prev = snapshot(h, start)
            doc['warmup'].append(prev)
            deadline = time.monotonic() + wait
            streak = 0
            while time.monotonic() < deadline:
                time.sleep(.25)
                now = snapshot(h, start)
                doc['warmup'].append(now)
                if now['page8']['mode'] != 3:
                    doc['anomalies'].append('mode_changed_in_warmup')
                    break
                if now['page8']['errors'] != prev['page8']['errors']:
                    doc['anomalies'].append('errors_changed_in_warmup')
                    break
                d_reads = diff32(now['page8']['reads'], prev['page8']['reads'])
                d_active = (diff32(now['page8']['hit'], prev['page8']['hit']) +
                            diff32(now['page8']['miss'], prev['page8']['miss']))
                streak = streak + 1 if d_reads and d_active >= d_reads * .5 else 0
                if streak >= 2:
                    doc['motion_detected'] = True
                    break
                prev = now
            print('motion', bool(doc.get('motion_detected')), flush=True)
            if not doc.get('motion_detected'):
                doc['anomalies'].append('no_sustained_motion_in_wait')
                return
        first = snapshot(h, start)
        doc['start'] = first
        last_mode = first['page8']['mode']
        deadline = time.monotonic() + seconds
        phase_due = time.monotonic() + 2
        full_due = time.monotonic() + 5
        previous = first
        while True:
            now_mono = time.monotonic()
            remain = deadline - now_mono
            if remain <= 0:
                break
            if now_mono >= full_due or remain <= .05:
                time.sleep(max(0, min(remain, max(0, full_due - now_mono))))
                cur = snapshot(h, start)
                doc['samples'].append(cur)
                p8 = cur['page8']
                last_mode = p8['mode']
                if p8['mode'] != 3:
                    doc['anomalies'].append('mode_%d_at_%.2fs' % (p8['mode'], cur['t']))
                if p8['errors'] != first['page8']['errors']:
                    doc['anomalies'].append('errors_at_%.2fs' % cur['t'])
                if cur['page7']['src'] != 2:
                    doc['anomalies'].append('src_%d_at_%.2fs' % (cur['page7']['src'], cur['t']))
                previous = cur
                full_due = time.monotonic() + 5
            elif now_mono >= phase_due:
                s, v = read(h, 7)
                if s != 0x232:
                    doc['anomalies'].append('phase_schema_' + hex(s))
                    break
                t = round(time.monotonic() - start, 4)
                if s == 0x233:
                    p7 = parse7(v, True)
                    doc['phase_samples'].append(dict(t=t, mode=last_mode, reads=v[1],
                                                     errors=0, seq=v[5] & 255,
                                                     src=v[5] >> 8 & 255,
                                                     pending=v[5] >> 16 & 255,
                                                     phase=v[5] >> 24, accepted=v[8],
                                                     retx=v[0], cadence=v[2],
                                                     all_empty=v[6],
                                                     residual=p7['residual']))
                else:
                    doc['phase_samples'].append(dict(t=t, mode=v[0] & 255, reads=v[1],
                                                     errors=v[2], seq=v[5] & 255,
                                                     src=v[5] >> 8 & 255,
                                                     pending=v[5] >> 16 & 255,
                                                     phase=v[5] >> 24, accepted=v[8]))
                phase_due = time.monotonic() + 2
            else:
                time.sleep(min(deadline - now_mono, phase_due - now_mono,
                               full_due - now_mono, .25))
        end = snapshot(h, start)
        doc['end'] = end
        doc['final'] = end
    except BaseException as exc:
        doc['anomalies'].append('error:' + repr(exc))
        raise
    finally:
        w.k32.CloseHandle(h)
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(json.dumps(doc, indent=2))
        print('saved', path, flush=True)


def main():
    ap = argparse.ArgumentParser(description='W237 wireless read-only relay telemetry')
    ap.add_argument('seconds', type=int, nargs='?', default=5)
    ap.add_argument('--wait-motion', type=int, default=0,
                    help='wait up to N s for two consecutive active polls, then capture')
    ap.add_argument('--out', type=Path)
    ap.add_argument('--capture', action='store_true',
                    help='force segmented capture even without --wait-motion')
    args = ap.parse_args()
    if args.seconds < 1:
        ap.error('seconds must be >= 1')
    if args.wait_motion or args.capture:
        capture(args.seconds, args.wait_motion, args.out)
    else:
        run(args.seconds, args.out)


if __name__ == '__main__':
    main()
