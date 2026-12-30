"""Dump raw receiver responses for selected target/page GET requests (read-only)."""
import argparse, ctypes, struct, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from probe_page8 import Device, w

ap = argparse.ArgumentParser()
ap.add_argument('--target', type=int, default=2)
ap.add_argument('--page', type=int, default=8)
a = ap.parse_args()
d = Device(True)
try:
    nonce = 0x1234abcd
    q = bytearray(w.request(nonce, False, a.page))
    q[3] = a.target
    print('request', q[:24].hex(' '))
    assert w.hid.HidD_SetFeature(d.h, bytes(q), 65)
    seen = set()
    for i in range(12):
        time.sleep(0.04)
        r = ctypes.create_string_buffer(65)
        assert w.hid.HidD_GetFeature(d.h, r, 65)
        raw = r.raw
        if raw not in seen:
            seen.add(raw)
            print(i, raw[:32].hex(' '))
finally:
    d.close()
