"""One-shot E8 transition-log reader. No configuration writes or HID loops.

Run only after E8 has been manually installed on the wired ORCUS mouse.
The stock beta10 GET handler rejects this private diagnostic.  A failed or
unmatched response stops the worker; there is no retry.
"""
import ctypes as C
import json
import secrets
import subprocess
import sys
import time

from phase_gpio_live import Device, REPORT
from phase_obs_firmware import REQUEST_LENGTH
from phase_burst_e8 import REPLY_LENGTH, packet, parse_payload


def wire_packet(nonce):
    q = bytearray(b'\0' + packet(nonce=nonce))
    q[1] = 0  # original Windows HID control envelope; stock thread sets A0
    assert len(q) == REPORT and q[4] == REQUEST_LENGTH and q[5:7] == bytes((1, 0x96))
    return bytes(q)


def decode_reply(nonce, raw):
    if len(raw) != REPORT or raw[0] != 0:
        raise IOError('unexpected HID length/report ID')
    if raw[5:7] != bytes((1, 0x96)):
        return None
    if raw[1] in (0xa2, 0xa3):
        raise IOError('E8 observation rejected or not installed; stop, no retry')
    if raw[1] != 0xa1:
        return None
    if raw[3] != 0 or raw[4] != REPLY_LENGTH:
        raise IOError('wrong E8 target/length; stop')
    return parse_payload(raw[7:7 + raw[4]], nonce)


def get_once():
    with Device() as d:
        info = d.validate()
        if not info.get('firmware_family', '').startswith('ZERO beta10-compatible'):
            raise IOError('Mouse is not beta10/E8-compatible; no experiment command sent')
        nonce = secrets.randbits(32) or 1
        q = C.create_string_buffer(wire_packet(nonce), REPORT)
        start = time.monotonic()
        if not d.h.HidD_SetFeature(d.handle, q, REPORT):
            raise IOError('one-shot read-only request transport failed')
        for _ in range(4):
            time.sleep(.03)
            raw = C.create_string_buffer(REPORT)
            if not d.h.HidD_GetFeature(d.handle, raw, REPORT):
                raise IOError('read-only reply transport failed')
            data = decode_reply(nonce, raw.raw)
            if data is not None:
                return dict(device=info, experiment='E8 one-shot GPIO/SPI counter log',
                            observation=data,
                            host_request_ms=round((time.monotonic() - start) * 1000, 2),
                            host_request_time_is_not_motion_latency=True,
                            frame_clock_verified=False)
        raise IOError('no matching E8 response; stopped without retry')


if __name__ == '__main__':
    if sys.argv[1:] == ['_worker']:
        print(json.dumps(get_once(), indent=2))
    elif sys.argv[1:] == ['--once']:
        try:
            p = subprocess.run([sys.executable, '-B', __file__, '_worker'],
                               capture_output=True, text=True, timeout=5)
            print(p.stdout, end='')
            if p.returncode:
                print(p.stderr or 'read aborted', file=sys.stderr)
                raise SystemExit(p.returncode)
        except subprocess.TimeoutExpired:
            raise SystemExit('One-shot E8 read exceeded 5 seconds; stopped, no retry.')
    else:
        raise SystemExit('Explicit one-shot only: python -B obs_e8_reader.py --once')
