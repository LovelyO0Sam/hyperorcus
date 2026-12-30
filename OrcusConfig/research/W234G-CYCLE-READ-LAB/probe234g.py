"""Host reader & analyzer for W234G cycle-read/gate-train lab (wired only).

W234G adds op10 (cycle-read) on top of W234F (schema 0x022F): repeat release
07:40=40, first frame marker, 7-byte Motion_Burst before/after 07:40=41 pause.

HID frame layout is the hardware-validated one shared with OrcusDriver.DiagRequest
and w167_diag.request: report id byte 0, q[3]=target, q[4]=8, q[5]=1, q[6]=op,
q[8]=0x7a, nonce q[9..13], magic q[13..15], payload q[15..]. The firmware packet is
q[1:] (64 bytes after the report id).

Examples (mouse on the pad; op 5/6/7 need continuous slow motion):
  python -B probe234g.py info
  python -B probe234g.py gate-train --interval-us 250 --count 8 --sync
  python -B probe234g.py cycle-read --interval-us 500 --count 4 --sync \
      --repeat 20 --interval 0.05
  python -B probe234g.py cycle-read --interval-us 500 --count 4 --sync \
      --read-after-pause --pause-delay-us 50 --repeat 20 --interval 0.05
  python -B probe234g.py reinit
"""
import argparse
import ctypes
import json
import os
import struct
import sys
import time
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'W225-LAB'))
import w167_diag as w

SCHEMA = 0x022F
COMPAT_SCHEMAS = (0x022E, 0x022F)
STATUS = {0: 'idle', 1: 'ok', 4: 'spi_timeout', 5: 'bank_restore_fail', 6: 'replay_fail',
          7: 'no_edge_timeout', 8: 'busy', 9: 'bad_dma_ptr', 10: 'sensor_not_ready'}


def _req(nonce, is_get, magic, payload=b'', target=0):
    q = bytearray(65)
    q[3] = target
    q[4] = 8
    q[5] = 1
    q[6] = 0x96 if is_get else 0x16
    q[8] = 0x7a
    struct.pack_into('<I', q, 9, nonce)
    q[13] = magic & 255
    q[14] = magic >> 8
    q[15:15 + len(payload)] = payload
    return bytes(q)


def _decode(raw, nonce, magic, is_get):
    """Return (status, payload bytes) for the first well-formed reply, else None."""
    want = 10 if not is_get else 58
    for s in (1, 0):
        st = raw[s]
        if st not in (0xa0, 0xa1, 0xa3):
            continue
        # A rejection carries no payload length byte (same as OrcusDriver.Diag).
        if raw[s + 7] != 0x7a or (st != 0xa3 and raw[s + 3] != want):
            continue
        if struct.unpack_from('<I', raw, s + 8)[0] != nonce:
            continue
        if struct.unpack_from('<H', raw, s + 12)[0] != magic:
            continue
        return st, raw[s:]
    return None


def summarize(words, raw_bytes, raw_mode=False):
    """Human-oriented view of the 12 result words + 32 result bytes of GET page 4.

    The 32-byte window holds 16 transition timestamps, (raw_mode / sweep) raw bytes,
    or (op 5) p3[0..2] + p7[0..6]."""
    w0, w1, w2, w3 = words[:4]
    op = w2 >> 24
    ts = [] if (raw_mode or op in (5, 9, 10)) else list(struct.unpack_from('<16H', raw_bytes, 16))
    out = dict(
        status=w0 & 0xFF,
        status_name=STATUS.get(w0 & 0xFF, '?'),
        changes=(w0 >> 8) & 0xFF,
        done=(w0 >> 16) & 0xFF,
        st17_pre=(w0 >> 24) & 0xFF,
        first=w1 & 0xFF, last=(w1 >> 8) & 0xFF, min=w1 >> 16 & 0xFF, max=w1 >> 24 & 0xFF,
        total_us=w2 & 0xFFFF, st17_post=(w2 >> 16) & 0xFF, op=op,
        t_pulse=w3 & 0xFFFF, t_release=w3 >> 16,
        timestamps=[t for t in ts if t > 0],
    )
    if op == 5:
        out['p3'] = list(raw_bytes[16:19])
        out['p7'] = list(raw_bytes[20:27])
        out['p3_bit7'] = (out['p3'][1] >> 7) & 1
        out['p7_bit7'] = (out['p7'][1] >> 7) & 1
        out['p3_obs_bit7'] = (out['p3'][2] >> 7) & 1
        out['p7_obs_bit7'] = (out['p7'][2] >> 7) & 1
        out['p7_dx'] = struct.unpack_from('<h', bytes(out['p7'][3:5]))[0]
        out['p7_dy'] = struct.unpack_from('<h', bytes(out['p7'][5:7]))[0]
        out['t_end1_us'] = out['t_pulse']
        out['t_end2_us'] = out['t_release']
        out['edge_gaps_us'] = []
        out['period_median_us'] = None
        out['period_fit_us'] = None
        return out
    if op == 8:
        # 16 per-cycle first-edge latencies, zero means no edge in that cycle
        # (or a cycle beyond done). t_pulse/t_release carry the first/last
        # release offsets relative to the train start.
        out['pulse_first_edge_us'] = list(ts)
        out['cycles_with_edge'] = sum(1 for t in ts[:out['done']] if t > 0)
        out['release_first_us'] = out['t_pulse']
        out['release_last_us'] = out['t_release']
        out['release_interval_avg_us'] = (
            round((out['release_last_us'] - out['release_first_us']) / (out['done'] - 1), 2)
            if out['done'] > 1 else None)
        out['edge_gaps_us'] = []
        out['period_median_us'] = None
        out['period_fit_us'] = None
        return out
    if op == 9:
        rx = list(raw_bytes[16:23])
        out['rx'] = rx
        out['read_after_pause'] = bool(raw_bytes[23] & 1)
        out['edge_latency_us'] = out['t_pulse']
        out['read_end_us'] = out['t_release']
        out['motion'] = bool(rx[1] & 0x80)
        out['obs'] = rx[1]
        out['obs2'] = rx[2]
        out['dx'] = struct.unpack_from('<h', bytes(rx[3:5]))[0]
        out['dy'] = struct.unpack_from('<h', bytes(rx[5:7]))[0]
        out['edge_gaps_us'] = []
        out['period_median_us'] = None
        out['period_fit_us'] = None
        return out
    if op == 10:
        cycles = []
        for i in range(4):
            lat, rx1, rx2, dx, dy = struct.unpack_from('<HBBhh', raw_bytes, 16 + 8 * i)
            cycles.append(dict(latency_us=lat, rx1=rx1, rx2=rx2, dx=dx, dy=dy,
                               motion=bool(rx1 & 0x80), valid=bool(rx2 == 0xBF)))
        out['cycles'] = cycles
        out['cycles_with_edge'] = sum(1 for c in cycles[:out['done']] if c['latency_us'] > 0)
        out['motion_cycles'] = sum(1 for c in cycles[:out['done']] if c['motion'])
        out['release_first_us'] = out['t_pulse']
        out['release_last_us'] = out['t_release']
        out['release_interval_avg_us'] = (
            round((out['release_last_us'] - out['release_first_us']) / (out['done'] - 1), 2)
            if out['done'] > 1 else None)
        out['edge_gaps_us'] = []
        out['period_median_us'] = None
        out['period_fit_us'] = None
        return out
    edges = out['timestamps']
    d = [edges[i + 1] - edges[i] for i in range(len(edges) - 1)]
    out['edge_gaps_us'] = d
    out['period_median_us'] = median(d) if d else None
    if len(edges) >= 3:
        n = len(edges)
        mx = (n - 1) / 2.0
        my = sum(edges) / n
        num = sum((i - mx) * (y - my) for i, y in enumerate(edges))
        den = sum((i - mx) ** 2 for i in range(n))
        out['period_fit_us'] = round(num / den, 2) if den else None
    else:
        out['period_fit_us'] = None
    if out['op'] in (1, 2):
        rel = out['t_release']
        out['edges_before_release'] = sum(1 for t in edges if t < rel)
        after = [t for t in edges if t >= rel]
        out['edges_after_release'] = len(after)
        out['first_edge_after_release_us'] = (after[0] - rel) if after else None
    if out['op'] == 7:
        rel = out['t_release']
        out['wr_start_us'] = out['t_pulse']
        out['wr_end_us'] = rel
        out['edges_after_write'] = len([t for t in edges if t >= rel])
        after = [t for t in edges if t >= rel]
        out['first_edge_after_write_us'] = (after[0] - rel) if after else None
    return out


class LabDevice:
    def __init__(self):
        paths = w.find_mouse(receiver=False)
        if len(paths) != 1:
            raise RuntimeError(f'expected 1 wired ORCUS H20 config interface (37B0:0042), found {len(paths)}')
        self.h = w.k32.CreateFileW(paths[0], 0, 3, None, 3, 0, None)
        if self.h == w.INVALID:
            raise RuntimeError('cannot open wired HID config interface')

    def close(self):
        w.k32.CloseHandle(self.h)

    def xfer(self, is_get, magic, payload=b'', attempts=25):
        nonce = struct.unpack('<I', os.urandom(4))[0] | 1
        q = _req(nonce, is_get, magic, payload)
        if not w.hid.HidD_SetFeature(self.h, q, 65):
            raise OSError(f'HidD_SetFeature failed WinError={ctypes.get_last_error()}')
        for _ in range(attempts):
            time.sleep(0.02)
            buf = ctypes.create_string_buffer(65)
            if not w.hid.HidD_GetFeature(self.h, buf, 65):
                raise OSError(f'HidD_GetFeature failed WinError={ctypes.get_last_error()}')
            res = _decode(buf.raw, nonce, magic, is_get)
            if res is not None:
                return res
        raise RuntimeError(f'timeout waiting for magic=0x{magic:04x}')

    def page8(self):
        st, raw = self.xfer(True, 0x7f58)
        if st not in (0xa0, 0xa1):
            raise RuntimeError(f'GET page 8 failed status=0x{st:02x}')
        return st, struct.unpack_from('<H', raw, 14)[0], struct.unpack_from('<3I', raw, 16)

    def check_schema(self):
        st, sc, words = self.page8()
        if sc != SCHEMA:
            raise RuntimeError(f'device schema is 0x{sc:04x}, this tool needs W234 (0x{SCHEMA:04x})')
        return st, sc, words

    def run_op(self, op, bank, reg, samples=128, gap_us=0, flags=0, arg0=0, arg1=0):
        """SET 0x7f5b then GET 0x7f54. Returns (set_status, summary dict)."""
        payload = struct.pack('<BBBBBBHH', op, bank, reg, samples, gap_us, flags, arg0, arg1)
        # Status 8 = the stock sensor path had a burst in flight at claim time (E1EC set);
        # nothing was touched, so a short wait and retry is safe (same as the W167 diag arm()).
        for attempt in range(12):
            st, _ = self.xfer(False, 0x7f5b, payload)
            gs, raw = self.xfer(True, 0x7f54)
            if struct.unpack_from('<I', raw, 16)[0] & 0xFF != 8 or attempt == 11:
                break
            time.sleep(0.003)
        if gs not in (0xa0, 0xa1):
            raise RuntimeError(f'GET page 4 failed status=0x{gs:02x}')
        words = struct.unpack_from('<12I', raw, 16)
        s = summarize(words, raw[16:64], raw_mode=bool(flags & 2))
        s['set_status'] = f'0x{st:02x}'
        if (flags & 2) or op in (4, 8, 9, 10):
            s['raw'] = list(raw[32:64])
        return st, s


def _int(x):
    return int(x, 0)


def _fmt(s):
    lines = [f"status={s['status_name']}({s['status']}) set={s['set_status']} done={s['done']} changes={s['changes']} "
             f"first/last/min/max={s['first']}/{s['last']}/{s['min']}/{s['max']} total={s['total_us']}us "
             f"st17={s['st17_pre']}->{s['st17_post']}"]
    if s['period_median_us'] is not None:
        lines.append(f"  edges={s['timestamps']} gaps={s['edge_gaps_us']} period median={s['period_median_us']}us fit={s['period_fit_us']}us")
    else:
        lines.append(f"  edges={s['timestamps']} (no period)")
    if 'first_edge_after_release_us' in s:
        lines.append(f"  t_pulse={s['t_pulse']}us t_release={s['t_release']}us edges_before_release={s['edges_before_release']} "
                     f"first_edge_after_release={s['first_edge_after_release_us']}us")
    if 'first_edge_after_write_us' in s:
        lines.append(f"  wr_start={s['wr_start_us']}us wr_end={s['wr_end_us']}us "
                     f"edges_after_write={s['edges_after_write']} first_edge_after_write={s['first_edge_after_write_us']}us")
    if s['op'] == 5 and 'p3' in s:
        p3 = ' '.join(f'{v:02x}' for v in s['p3'])
        p7 = ' '.join(f'{v:02x}' for v in s['p7'])
        lines.append(f"  p3=[{p3}] (bit7={s['p3_bit7']}) t_end1={s['t_end1_us']}us -> "
                     f"p7=[{p7}] (bit7={s['p7_bit7']}, dx={s['p7_dx']}, dy={s['p7_dy']}) t_end2={s['t_end2_us']}us")
    if 'raw' in s and s['op'] not in (4, 5):
        lines.append('  raw=' + ' '.join(f'{v:02x}' for v in s['raw'][:32]))
    return '\n'.join(lines)


FIRMWARE = {0x0225: 'W225/W226', 0x0227: 'W227', 0x0228: 'W228', 0x0229: 'W229', 0x022A: 'W230',
            0x022B: 'W231', 0x022C: 'W232', 0x022D: 'W233', 0x022E: 'W234', 0x022F: 'W234b'}


def cmd_info(d, args):
    """GET page 8 is read-only. Layout: W222..W233 = flags|fpsId<<8|mode<<16|status<<24, fpsHz, maxCpi;
    W234/W234b = status|op<<8|mode<<16, 0, schema."""
    st, sc, words = d.page8()
    out = dict(op='info', status=f'0x{st:02x}', schema=f'0x{sc:04x}', firmware=FIRMWARE.get(sc, 'stock/unknown'),
               is_w234=sc in COMPAT_SCHEMAS, is_w234b=sc == SCHEMA)
    if sc in COMPAT_SCHEMAS:
        out.update(hw_status=words[0] & 0xFF, hw_op=(words[0] >> 8) & 0xFF, hw_mode=(words[0] >> 16) & 0xFF)
    else:
        out.update(flags=words[0] & 0xFF, fps_id=(words[0] >> 8) & 0xFF, mode=(words[0] >> 16) & 0xFF,
                   sensor_status=words[0] >> 24, fps_hz=words[1], max_cpi=words[2] & 0xFFFF)
    return out


def cmd_scan(d, args):
    flags = (1 if args.allow_bank1 else 0) | (2 if args.raw else 0) | (4 if args.replay else 0)
    runs = []
    for i in range(args.repeat):
        if i:
            time.sleep(args.interval)
        st, s = d.run_op(0, args.bank, args.reg, args.samples, args.gap_us, flags)
        runs.append(s)
    return dict(op='scan', bank=args.bank, reg=f'0x{args.reg:02x}', samples=args.samples, gap_us=args.gap_us, runs=runs)


def cmd_sweep(d, args):
    flags = (1 if args.allow_bank1 else 0) | (2 if args.raw else 0) | (4 if args.replay else 0)
    st, s = d.run_op(4, args.bank, args.start, min(args.samples, 48), args.gap_us, flags, arg0=args.count)
    hits = [(s['raw'][2 * i], s['raw'][2 * i + 1]) for i in range(s['changes'])]
    return dict(op='sweep', bank=args.bank, start=f'0x{args.start:02x}', count=args.count, samples=min(args.samples, 48),
                status=s['status_name'], st17_pre=s['st17_pre'], st17_post=s['st17_post'],
                hits=[dict(reg=f'0x{r:02x}', changes=c) for r, c in hits])


def cmd_discover(d, args):
    flags = (1 if args.allow_bank1 else 0) | (4 if args.replay else 0)
    out = dict(op='discover', bank=args.bank, sweeps=[], scans=[])
    hits = []
    start = args.start
    while start < 0x7F:
        count = min(30, 0x7F - start)
        st, s = d.run_op(4, args.bank, start, 48, 0, flags, arg0=count)
        if s['status'] != 1:
            out['sweeps'].append(dict(start=f'0x{start:02x}', status=s['status_name']))
            break
        h = [(s['raw'][2 * i], s['raw'][2 * i + 1]) for i in range(s['changes'])]
        out['sweeps'].append(dict(start=f'0x{start:02x}', count=count,
                                  hits=[dict(reg=f'0x{r:02x}', changes=c) for r, c in h]))
        hits += [r for r, _ in h]
        start += count
    out['changing_regs'] = [f'{args.bank}:{r:02X}' for r in hits]
    for r in hits:
        runs = []
        for i in range(args.repeat):
            if i:
                time.sleep(args.interval)
            st, s = d.run_op(0, args.bank, r, 128, 0, flags | 2)
            runs.append(s)
        out['scans'].append(dict(reg=f'0x{r:02x}', runs=runs))
    return out


def cmd_hold(d, args):
    flags = ((1 if args.allow_bank1 else 0) | (2 if args.raw else 0) |
             (8 if getattr(args, 'sync', False) else 0))
    holds = [int(x, 0) for x in args.holds.split(',')]
    out = dict(op='hold-0740', bank=args.bank, reg=f'0x{args.reg:02x}', runs=[])
    for hv in holds:
        for i in range(args.repeat):
            if i:
                time.sleep(args.interval)
            st, s = d.run_op(1, args.bank, args.reg, args.samples, args.gap_us, flags, arg0=hv)
            out['runs'].append(dict(hold_us=hv, **s))
    return out


def cmd_pulse(d, args):
    flags = ((1 if args.allow_bank1 else 0) | (2 if args.raw else 0) |
             (8 if getattr(args, 'sync', False) else 0))
    phases = [int(x, 0) for x in args.phases.split(',')]
    out = dict(op='pulse-0740', bank=args.bank, reg=f'0x{args.reg:02x}', width_us=args.width, runs=[])
    for ph in phases:
        for i in range(args.repeat):
            if i:
                time.sleep(args.interval)
            st, s = d.run_op(2, args.bank, args.reg, args.samples, args.gap_us, flags, arg0=ph, arg1=args.width)
            out['runs'].append(dict(phase_us=ph, **s))
    return out


def cmd_period(d, args):
    flags = (4 | (2 if args.raw else 0) | (8 if getattr(args, 'sync', False) else 0) |
             (16 if getattr(args, 'w233_order', False) else 0))
    pts = [(int(u, 0), int(sf, 0)) for u, sf in (p.split(',') for p in args.points.split(';'))]
    out = dict(op='period-0742', bank=args.bank, reg=f'0x{args.reg:02x}',
               sync=bool(getattr(args, 'sync', False)),
               w233_order=bool(getattr(args, 'w233_order', False)), points=[])
    for u, sf in pts:
        for i in range(args.repeat):
            if i:
                time.sleep(args.interval)
            st, s = d.run_op(3, args.bank, args.reg, args.samples, args.gap_us, flags, arg0=u, arg1=sf)
            out['points'].append(dict(U=u, slow_fast=sf, nominal_us=round(u * sf * 1.25, 2), **s))
    return out


def cmd_reinit(d, args):
    st, _ = d.xfer(False, 0x7f5f)
    gs, raw = d.xfer(True, 0x7f54)
    words = struct.unpack_from('<12I', raw, 16)
    s = summarize(words, raw[16:64])
    return dict(op='reinit', set_status=f'0x{st:02x}', status=s['status_name'])


def cmd_gate(d, args):
    # op8 always runs in Bank 7; bit0 satisfies the firmware's nonzero-bank
    # guard, bit3 selects public sync, bit4 selects the W233 original state.
    flags = 1 | (8 if getattr(args, 'sync', False) else 0) | (
        16 if getattr(args, 'w233_order', False) else 0)
    st, s = d.run_op(8, 7, args.reg, samples=16, gap_us=0, flags=flags,
                     arg0=args.interval_us, arg1=args.count)
    return dict(op='gate-train', reg=f'0x{args.reg:02x}', interval_us=args.interval_us,
                count=args.count, sync=bool(getattr(args, 'sync', False)),
                w233_order=bool(getattr(args, 'w233_order', False)), runs=[s])


def cmd_pause_read(d, args):
    flags = (1 | (8 if getattr(args, 'sync', False) else 0) |
             (16 if getattr(args, 'w233_order', False) else 0) |
             (32 if getattr(args, 'read_after_pause', False) else 0))
    runs = []
    for i in range(args.repeat):
        if i:
            time.sleep(args.interval)
        st, s = d.run_op(9, 7, args.reg, samples=1, gap_us=0, flags=flags,
                         arg0=args.timeout_us, arg1=args.pause_delay_us)
        runs.append(s)
    return dict(op='pause-read', reg=f'0x{args.reg:02x}', timeout_us=args.timeout_us,
                pause_delay_us=args.pause_delay_us,
                sync=bool(getattr(args, 'sync', False)),
                w233_order=bool(getattr(args, 'w233_order', False)),
                read_after_pause=bool(getattr(args, 'read_after_pause', False)),
                motion_runs=sum(1 for r in runs if r.get('motion')), runs=runs)


def cmd_cycle_read(d, args):
    # op10 does not force replay in the probe's op table; host sets flags
    # bit2 so the stock recipe is always restored on exit.
    flags = 4 | 1 | (8 if getattr(args, 'sync', False) else 0) | (
        16 if getattr(args, 'w233_order', False) else 0) | (
        32 if getattr(args, 'read_after_pause', False) else 0)
    runs = []
    for i in range(args.repeat):
        if i:
            time.sleep(args.interval)
        st, s = d.run_op(10, 7, args.reg, samples=4, gap_us=min(args.pause_delay_us, 255),
                         flags=flags, arg0=args.interval_us, arg1=min(args.count, 4))
        runs.append(s)
    return dict(op='cycle-read', reg=f'0x{args.reg:02x}', interval_us=args.interval_us,
                count=min(args.count, 4), pause_delay_us=args.pause_delay_us,
                sync=bool(getattr(args, 'sync', False)),
                w233_order=bool(getattr(args, 'w233_order', False)),
                read_after_pause=bool(getattr(args, 'read_after_pause', False)),
                total_cycles=sum(r['done'] for r in runs),
                total_motion_cycles=sum(r.get('motion_cycles', 0) for r in runs),
                runs=runs)


def _run_window(d, fn, duration_s, interval_s):
    """Loop fn() until duration_s elapses (or once if duration_s <= 0)."""
    runs = []
    t0 = time.monotonic()
    while True:
        runs.append(fn())
        if duration_s <= 0 or (time.monotonic() - t0) >= duration_s:
            break
        if interval_s > 0:
            time.sleep(interval_s)
    return runs


def cmd_burst_pair(d, args):
    flags = (1 if args.allow_bank1 else 0) | (4 if args.replay else 0)
    gaps = [int(x, 0) for x in args.gaps.split(',')]
    banks = [int(x, 0) for x in args.banks.split(',')]
    runs = []
    t0 = time.monotonic()
    idx = 0
    while True:
        bk = banks[idx % len(banks)]
        gp = gaps[idx % len(gaps)]
        b_flags = flags | (1 if bk != 0 else 0)
        st, s = d.run_op(5, bk, args.reg, 1, gp, b_flags)
        s['bank'] = bk
        s['gap_us'] = gp
        s['t_s'] = round(time.monotonic() - t0, 3)
        runs.append(s)
        idx += 1
        if args.duration <= 0 and idx >= len(banks) * len(gaps) * args.repeat:
            break
        if args.duration > 0 and (time.monotonic() - t0) >= args.duration:
            break
        if args.interval > 0:
            time.sleep(args.interval)
    with_p3 = [r for r in runs if r.get('p3_bit7') == 1]
    with_motion = [r for r in runs if r.get('p3_bit7') == 1 or r.get('p7_bit7') == 1]
    return dict(
        op='burst-pair', reg=f'0x{args.reg:02x}', total=len(runs),
        p3_bit7_hits=len(with_p3), any_bit7_hits=len(with_motion),
        p3_then_p7_bit7=[r['p7_bit7'] for r in with_p3],
        p3_then_p7_nonzero_delta=sum(1 for r in with_p3 if r['p7_dx'] or r['p7_dy']),
        runs=runs,
    )


def cmd_burst_scan(d, args):
    flags = (1 if args.allow_bank1 else 0) | (2 if args.raw else 0) | (4 if args.replay else 0)
    t0 = time.monotonic()
    runs = []
    while True:
        st, s = d.run_op(6, args.bank, args.reg, args.samples, args.gap_us, flags)
        s['t_s'] = round(time.monotonic() - t0, 3)
        runs.append(s)
        if args.duration <= 0 and len(runs) >= args.repeat:
            break
        if args.duration > 0 and (time.monotonic() - t0) >= args.duration:
            break
        if args.interval > 0:
            time.sleep(args.interval)
    hit_runs = [r for r in runs if r['changes'] >= 1]
    return dict(
        op='burst-scan', bank=args.bank, reg=f'0x{args.reg:02x}', samples=args.samples,
        total=len(runs), hit_runs=len(hit_runs),
        periods_fit_us=[r['period_fit_us'] for r in hit_runs if r.get('period_fit_us')],
        runs=runs,
    )


def cmd_write_window(d, args):
    flags = (1 if args.allow_bank1 else 0) | (2 if args.raw else 0) | 4
    delays = [int(x, 0) for x in args.delays.split(',')]
    t0 = time.monotonic()
    runs = []
    idx = 0
    while True:
        dl = delays[idx % len(delays)]
        st, s = d.run_op(7, args.bank, 0x16, args.samples, args.gap_us, flags, arg0=dl, arg1=args.u_val)
        s['delay_us'] = dl
        s['u_val'] = args.u_val
        s['t_s'] = round(time.monotonic() - t0, 3)
        runs.append(s)
        idx += 1
        if args.duration <= 0 and idx >= len(delays) * args.repeat:
            break
        if args.duration > 0 and (time.monotonic() - t0) >= args.duration:
            break
        if args.interval > 0:
            time.sleep(args.interval)
    ok_runs = [r for r in runs if r['status'] == 1]
    stalled = [r for r in ok_runs if r.get('first_edge_after_write_us') is None or r['first_edge_after_write_us'] > 300]
    return dict(
        op='write-window', bank=args.bank, u_val=args.u_val, total=len(runs),
        edge_locked=len(ok_runs), stalled=len(stalled), runs=runs,
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    for name in ('info', 'scan', 'sweep', 'discover', 'hold-0740', 'pulse-0740', 'period-0742',
                 'gate-train', 'pause-read', 'cycle-read',
                 'burst-pair', 'burst-scan', 'write-window', 'reinit'):
        p = sub.add_parser(name)
        p.add_argument('--bank', type=_int, default=0)
        p.add_argument('--reg', type=_int, default=0x16 if name in ('burst-pair', 'burst-scan') else 0x07)
        p.add_argument('--allow-bank1', action='store_true', help='permit a non-zero bank (opt-in)')
        p.add_argument('--samples', type=int, default=128)
        p.add_argument('--gap-us', type=int, default=0)
        p.add_argument('--raw', action='store_true')
        p.add_argument('--replay', action='store_true', help='replay the stock recipe after a read-only op')
        p.add_argument('--repeat', type=int, default=1, help='run the probe N times')
        p.add_argument('--interval', type=float, default=1.0, help='seconds between repeats')
        p.add_argument('--duration', type=float, default=0.0, help='continuous capture window in seconds (for moving ops)')
        p.add_argument('--out', type=Path, default=None)
        p.add_argument('--quiet', action='store_true', help='summary only, no JSON dump')
        if name in ('scan', 'discover'):
            p.add_argument('--moving', action='store_true', help='repeat every ~1 s for 12 s: keep the mouse moving')
        if name in ('sweep', 'discover'):
            p.add_argument('--start', type=_int, default=0x02)
        if name == 'sweep':
            p.add_argument('--count', type=_int, default=30)
        if name == 'discover':
            p.set_defaults(repeat=1)
        if name == 'hold-0740':
            p.add_argument('--holds', default='300,600,1000', help='comma list of hold lengths in us (<=2000)')
            p.add_argument('--sync', action='store_true',
                           help='W234D only: apply public sync config before the 41 hold')
            p.set_defaults(samples=160)
        if name == 'pulse-0740':
            p.add_argument('--phases', default='10,30,50,70', help='comma list of delays after the edge in us')
            p.add_argument('--width', type=int, default=10, help='07:40=0x41 pulse width in us (<=500)')
            p.add_argument('--sync', action='store_true',
                           help='W234D only: apply public sync config before the edge-synced pulse')
            p.set_defaults(samples=64)
        if name == 'period-0742':
            p.add_argument('--points', default='0x19,3;0x14,4;0x64,1;0x63,1;0x65,1;0x28,1',
                           help='pairs U,slowfast separated by ; (U 16..120, slowfast 0..5)')
            p.add_argument('--sync', action='store_true',
                           help='W234C/W234D: apply public PAW3950/3955 sync config before the 07:40 pulse')
            p.add_argument('--w233-order', action='store_true',
                           help='W234D only with --sync: after sync table, overwrite 06:53/62 with slowfast and 07:42 with U')
            p.set_defaults(samples=128)
        if name == 'gate-train':
            p.add_argument('--interval-us', type=int, default=250,
                           help='release-to-release target period in us (120..1000; 250 is the polling-safe default)')
            p.add_argument('--count', type=int, default=8,
                           help='number of release cycles (1..16)')
            p.add_argument('--sync', action='store_true',
                           help='apply public sync config before the train')
            p.add_argument('--w233-order', action='store_true',
                           help='with --sync: use W233 original 05/05, 8F/70, U=0x14')
            p.set_defaults(reg=0x17)
        if name == 'pause-read':
            p.add_argument('--timeout-us', type=int, default=2000,
                           help='wait timeout for the first frame marker after release (100..2000)')
            p.add_argument('--pause-delay-us', type=int, default=0,
                           help='delay after writing 07:40=41 before the paused read (<=500)')
            p.add_argument('--read-after-pause', action='store_true',
                           help='pause first, wait pause-delay-us, then read; otherwise read then pause')
            p.add_argument('--sync', action='store_true',
                           help='apply public sync config before the cycle')
            p.add_argument('--w233-order', action='store_true',
                           help='with --sync: use W233 original 05/05, 8F/70, U=0x14')
            p.set_defaults(reg=0x17, interval=0.05)
        if name == 'cycle-read':
            p.add_argument('--interval-us', type=int, default=500,
                           help='release-to-release target period in us (250..2000)')
            p.add_argument('--count', type=int, default=4,
                           help='number of gate/read cycles per run (1..4)')
            p.add_argument('--pause-delay-us', type=int, default=0,
                           help='delay after pause before the read (0..255, read-after-pause only)')
            p.add_argument('--read-after-pause', action='store_true',
                           help='pause first, delay, then read; otherwise read then pause')
            p.add_argument('--sync', action='store_true',
                           help='apply public sync config before the cycles')
            p.add_argument('--w233-order', action='store_true',
                           help='with --sync: use W233 original 05/05, 8F/70, U=0x14')
            p.set_defaults(reg=0x17, interval=0.05)
        if name == 'burst-pair':
            p.add_argument('--gaps', default='10,30', help='comma list of gap_us between 3B and 7B bursts')
            p.add_argument('--banks', default='0,7', help='comma list of banks to compare (requires --allow-bank1 if nonzero)')
            p.set_defaults(interval=0.2)
        if name == 'burst-scan':
            p.set_defaults(samples=128, interval=0.2)
        if name == 'write-window':
            p.add_argument('--delays', default='5,20,40,70', help='comma list of post-edge write delays in us')
            p.add_argument('--u-val', type=_int, default=92, help='07:42 U value (16..120)')
            p.set_defaults(samples=80, interval=0.3)
    args = ap.parse_args()
    if getattr(args, 'w233_order', False) and not getattr(args, 'sync', False):
        ap.error('--w233-order requires --sync')
    if getattr(args, 'moving', False):
        args.repeat = max(args.repeat, 12)
        args.interval = 1.0
    d = LabDevice()
    try:
        info = cmd_info(d, args)
        if args.cmd != 'info' and not info['is_w234']:
            raise RuntimeError(f"device runs schema {info['schema']}, not W234/W234b; flash W234b first")
        if args.cmd in ('burst-pair', 'burst-scan', 'write-window') and not info['is_w234b']:
            raise RuntimeError(f"device runs schema {info['schema']}, {args.cmd} requires W234b (0x{SCHEMA:04x})")
        fn = dict(info=cmd_info, scan=cmd_scan, sweep=cmd_sweep, discover=cmd_discover, **{'hold-0740': cmd_hold},
                  **{'pulse-0740': cmd_pulse}, **{'period-0742': cmd_period},
                  **{'gate-train': cmd_gate},
                  **{'pause-read': cmd_pause_read},
                  **{'cycle-read': cmd_cycle_read},
                  **{'burst-pair': cmd_burst_pair}, **{'burst-scan': cmd_burst_scan},
                  **{'write-window': cmd_write_window}, reinit=cmd_reinit)[args.cmd]
        out = fn(d, args)
        out['device'] = info
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(json.dumps(out, indent=2, default=str), encoding='utf-8')
        if not args.quiet:
            print(json.dumps(out, indent=2, default=str))
            print()
            print('--- summary ---')
        _print_summary(out)
    finally:
        d.close()


def _print_summary(out):
    if out['op'] == 'info':
        print(out)
    elif out['op'] in ('scan', 'hold-0740', 'pulse-0740'):
        for r in out['runs']:
            tag = ''.join(f'{k}={r[k]} ' for k in ('hold_us', 'phase_us') if k in r)
            print(tag)
            print(_fmt(r))
    elif out['op'] == 'period-0742':
        for r in out['points']:
            print(f"U={r['U']} slow_fast={r['slow_fast']} nominal={r['nominal_us']}us")
            print(_fmt(r))
    elif out['op'] == 'gate-train':
        r = out['runs'][0]
        print(f"interval={out['interval_us']}us count={out['count']} sync={out['sync']} "
              f"w233_order={out['w233_order']} reg={out['reg']}")
        print(f"status={r['status_name']}({r['status']}) changes={r['changes']} done={r['done']} "
              f"cycles_with_edge={r.get('cycles_with_edge')} total_us={r['total_us']}")
        print(f"release_first={r.get('release_first_us')}us release_last={r.get('release_last_us')}us "
              f"avg_interval={r.get('release_interval_avg_us')}us")
        print(f"first_edge_us={r.get('pulse_first_edge_us', [])[:r['done']]}")
    elif out['op'] == 'pause-read':
        print(f"reg={out['reg']} timeout={out['timeout_us']}us pause_delay={out['pause_delay_us']}us "
              f"sync={out['sync']} w233_order={out['w233_order']} read_after_pause={out['read_after_pause']} "
              f"motion_runs={out['motion_runs']}/{len(out['runs'])}")
        for i, r in enumerate(out['runs'][:20]):
            rx = ' '.join(f'{x:02X}' for x in r.get('rx', []))
            print(f"#{i} status={r['status_name']}({r['status']}) edge={r.get('edge_latency_us')}us "
                  f"read_end={r.get('read_end_us')}us motion={r.get('motion')} "
                  f"dx={r.get('dx')} dy={r.get('dy')} rx=[{rx}]")
    elif out['op'] == 'cycle-read':
        print(f"reg={out['reg']} interval={out['interval_us']}us count={out['count']} "
              f"sync={out['sync']} w233_order={out['w233_order']} "
              f"read_after_pause={out['read_after_pause']} "
              f"motion_cycles={out['total_motion_cycles']}/{out['total_cycles']}")
        for i, r in enumerate(out['runs'][:10]):
            print(f"#{i} status={r['status_name']}({r['status']}) changes={r['changes']} done={r['done']} "
                  f"release_avg={r.get('release_interval_avg_us')}us")
            for j, c in enumerate(r.get('cycles', [])):
                print(f"  cycle{j}: lat={c['latency_us']}us rx1={c['rx1']:02X} rx2={c['rx2']:02X} "
                      f"dx={c['dx']} dy={c['dy']} motion={c['motion']}")
    elif out['op'] in ('sweep', 'reinit'):
        print(out)
    elif out['op'] == 'burst-pair':
        print(f"total={out['total']} p3_bit7_hits={out['p3_bit7_hits']} any_bit7_hits={out['any_bit7_hits']} "
              f"p7_bit7_after_p3={out['p3_then_p7_bit7']} p7_nonzero_delta={out['p3_then_p7_nonzero_delta']}")
        for r in out['runs'][:10]:
            print(f"t={r['t_s']}s bank={r['bank']} gap={r['gap_us']}us")
            print(_fmt(r))
    elif out['op'] == 'burst-scan':
        print(f"total={out['total']} hit_runs={out['hit_runs']} fits={out['periods_fit_us']}")
        for r in out['runs'][:10]:
            if r['changes'] or len(out['runs']) <= 3:
                print(f"t={r['t_s']}s")
                print(_fmt(r))
    elif out['op'] == 'write-window':
        print(f"total={out['total']} edge_locked={out['edge_locked']} stalled={out['stalled']}")
        for r in out['runs'][:10]:
            if r['status'] == 1 or len(out['runs']) <= 4:
                print(f"t={r['t_s']}s delay={r['delay_us']}us U={r['u_val']}")
                print(_fmt(r))
    elif out['op'] == 'discover':
        for sv in out['sweeps']:
            print('sweep', sv)
        print('changing regs:', ' '.join(out['changing_regs']) or '(none)')
        for sc in out['scans']:
            print(f"scan bank {out['bank']} reg {sc['reg']}")
            for r in sc['runs']:
                print(_fmt(r))


if __name__ == '__main__':
    main()
