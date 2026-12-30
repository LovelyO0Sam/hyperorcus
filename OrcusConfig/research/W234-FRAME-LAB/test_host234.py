"""Interop: probe234.py HID frames in, real W234 Thumb firmware (Unicorn) out, probe234 parsing back.

Catches host/firmware layout drift without a device. Run after build234.py + test234.py.
"""
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB))
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))
sys.path.insert(0, str(LAB.parent / 'W63-V3-DPLL-LAB'))

import build234 as B
import probe234 as H
import test234 as T
from pair import Arm, S, M

NONCE = 0x12345679


class FakeMouse(H.LabDevice):
    """W234 firmware in Unicorn behind the probe234.LabDevice interface."""

    def __init__(self, im, **sensor):
        self.m = Arm(im, layout=S.LAYOUT)
        self.s = T.SimSensor(self.m, **sensor)
        self.nonce = NONCE

    def close(self):
        self.m.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def hid(self, q):
        # The stock USB path hands the firmware the 64 bytes after the report id.
        self.m.uc.mem_write(B.PACKET, q[1:])
        self.m.run(M.GROUP1, count=4000000)
        return bytes([0]) + bytes(self.m.uc.mem_read(B.PACKET, 64))

    def xfer(self, is_get, magic, payload=b'', attempts=25):
        self.nonce = (self.nonce + 2) & 0xFFFFFFFF or NONCE
        q = H._req(self.nonce, is_get, magic, payload)
        assert len(q) == 65 and q[0] == 0 and q[1:3] == bytes(2)
        raw = self.hid(q)
        res = H._decode(raw, self.nonce, magic, is_get)
        if res is None:
            raise RuntimeError(f'timeout waiting for magic=0x{magic:04x}')
        return res


def run_all():
    b, im = B.build()
    results = {}

    # 1. info: GET page 8 through the HID layout identifies W234b (0x022F)
    with FakeMouse(im) as d:
        info = H.cmd_info(d, None)
        assert info['is_w234'] and info['is_w234b'] and info['schema'] == '0x022f', info
    results['info'] = info

    # 2. scan: timestamp mode yields a frame-period estimate; raw mode yields the values
    with FakeMouse(im, frame_us=94) as d:
        st, s = d.run_op(0, 0, 0x07, samples=80, gap_us=0, flags=0)
        assert st == 0xA0 and s['status'] == 1 and s['op'] == 0 and s['done'] == 80, s
        assert len(s['timestamps']) >= 8 and 85 <= s['period_median_us'] <= 105, s
        assert s['period_fit_us'] is not None and 85 <= s['period_fit_us'] <= 105, s
        assert 'raw' not in s
        st, r = d.run_op(0, 0, 0x07, samples=32, gap_us=0, flags=2)
        assert st == 0xA0 and r['status'] == 1 and r['timestamps'] == [] and r['period_median_us'] is None, r
        assert len(r['raw']) == 32 and len(set(r['raw'])) >= 3, r
        assert d.s.bank == 0 and d.s.replays == 0
    results['scan_period_us'] = s['period_fit_us']

    # 3. hold: derived release-relative fields come out of the real op-1 result words
    with FakeMouse(im, frame_us=94, pulse_mode='hold', changing_regs={(0, 0x07)}) as d:
        st, s = d.run_op(1, 0, 0x07, samples=160, gap_us=0, flags=0, arg0=600)
        assert st == 0xA0 and s['status'] == 1 and s['op'] == 1
        assert s['t_pulse'] == 0 and s['t_release'] >= 600
        assert s['edges_before_release'] == 0 and s['edges_after_release'] >= 3
        assert 0 <= s['first_edge_after_release_us'] <= 110, s
        assert d.s.replays == 1
    results['hold'] = dict(t_release=s['t_release'], first_edge_after_release_us=s['first_edge_after_release_us'])

    # 4. pulse: trigger vs free-run must be distinguishable from the host-side summary alone
    seen = {}
    for pmode in ('trigger', 'none'):
        rel = []
        for phase in (10, 50):
            with FakeMouse(im, frame_us=100, pulse_mode=pmode) as d:
                st, s = d.run_op(2, 0, 0x07, samples=64, gap_us=0, flags=0, arg0=phase, arg1=10)
                assert st == 0xA0 and s['status'] == 1 and s['op'] == 2
                assert phase <= s['t_pulse'] <= phase + 30 and s['t_release'] >= s['t_pulse'] + 10
                rel.append(s['first_edge_after_release_us'])
        seen[pmode] = rel
    assert abs(seen['trigger'][0] - seen['trigger'][1]) <= 15, seen
    assert abs(seen['none'][0] - seen['none'][1]) >= 20, seen
    results['pulse_first_edge_after_release'] = seen

    # 5. period: nominal vs measured frame period for the 8 kHz working point
    with FakeMouse(im, period_fn=lambda regs: round(regs.get((7, 0x42), 25) * regs.get((6, 0x62), 3) * 1.25)) as d:
        st, s = d.run_op(3, 0, 0x07, samples=128, gap_us=0, flags=4, arg0=100, arg1=1)
        assert st == 0xA0 and s['status'] == 1 and s['op'] == 3
        assert 115 <= s['period_fit_us'] <= 135, s
    results['period_U100_sf1_us'] = s['period_fit_us']

    # 6. sweep: (reg, changes) pairs decode through the raw byte window
    with FakeMouse(im, frame_us=94, changing_regs={(0, 0x07), (0, 0x08)}) as d:
        out = H.cmd_sweep(d, type('A', (), dict(bank=0, start=0x05, count=8, samples=48, gap_us=0, allow_bank1=False, raw=False, replay=False))())
        assert out['status'] == 'ok' and [h['reg'] for h in out['hits']] == ['0x07', '0x08'], out
        assert all(h['changes'] > 0 for h in out['hits'])
    results['sweep'] = out['hits']

    # 7. Statuses reach the host as names, not just codes
    with FakeMouse(im, ready=0) as d:
        st, s = d.run_op(0, 0, 0x07)
        assert st == 0xA3 and s['status_name'] == 'sensor_not_ready', (hex(st), s)
    with FakeMouse(im, fail_bank0=True) as d:
        st, s = d.run_op(3, 0, 0x07, samples=16, arg0=100, arg1=1)
        assert st == 0xA3 and s['status_name'] == 'bank_restore_fail', (hex(st), s)
    results['status_names'] = True

    # 8. Rejections never reach the firmware (A3 passthrough is still a decoded reply)
    with FakeMouse(im) as d:
        st, _ = d.xfer(False, 0x7f5b, struct.pack('<BBBBBBHH', 0, 1, 0x53, 8, 0, 0, 0, 0))
        assert st == 0xA3 and d.s.xfer_count == 0
    results['guards_roundtrip'] = True

    # 9. burst-pair: op=5 host summary parses p3, p7, bit7, and nonzero delta on both Bank 0 & Bank 7
    with FakeMouse(im, frame_us=50, changing_regs={(0, 0x16), (7, 0x16)}, partial_clears_motion=True) as d:
        d.s.t_us = 1070
        out = H.cmd_burst_pair(d, type('A', (), dict(
            reg=0x16, gaps='5', banks='0,7', allow_bank1=True, replay=False, repeat=1, duration=0.0, interval=0.0))())
        assert out['total'] == 2 and out['p3_bit7_hits'] == 2 and out['p3_then_p7_bit7'] == [0, 0], out
        assert out['p3_then_p7_nonzero_delta'] == 2 and out['runs'][0]['p7_dx'] != 0
    results['burst_pair'] = dict(total=out['total'], p7_bit7=out['p3_then_p7_bit7'], dx=out['runs'][0]['p7_dx'])

    # 10. burst-scan: op=6 host summary recovers frame period from 3B motion bit7 edges
    with FakeMouse(im, frame_us=55, changing_regs={(0, 0x16)}, partial_clears_motion=True) as d:
        out = H.cmd_burst_scan(d, type('A', (), dict(
            bank=0, reg=0x16, samples=64, gap_us=8, allow_bank1=False, raw=False, replay=False,
            repeat=1, duration=0.0, interval=0.0))())
        assert out['hit_runs'] == 1 and 45 <= out['periods_fit_us'][0] <= 70, out
    results['burst_scan_period_us'] = out['periods_fit_us'][0]

    # 11. write-window: op=7 host summary distinguishes clean continuation vs stall
    with FakeMouse(im, frame_us=55, changing_regs={(0, 0x16), (0, 0x17)},
                   period_fn=lambda regs: round(regs.get((7, 0x42), 25) * 1.36) if regs.get((7, 0x42), 25) > 37 else 55,
                   stall_write_window=(0, 30)) as d:
        out = H.cmd_write_window(d, type('A', (), dict(
            bank=0, samples=60, gap_us=0, allow_bank1=False, raw=False,
            delays='0,40', u_val=92, repeat=1, duration=0.0, interval=0.0))())
        assert out['total'] == 2 and out['edge_locked'] == 2 and out['stalled'] == 1, out
    results['write_window'] = dict(edge_locked=out['edge_locked'], stalled=out['stalled'])

    print('HOST/FIRMWARE INTEROP PASSED')
    for k, v in results.items():
        print(f'  {k}: {v}')
    return results


if __name__ == '__main__':
    run_all()
