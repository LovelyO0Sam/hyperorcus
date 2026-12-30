"""Receiver-relay page-8 regression for W228 (old) and W229 (fixed).

Stock Crystal CPURAD 0x0E0B3130..0x0E0B31D6 scans packet[1..q[4]] and
forwards packet[0..last_nonzero_index+5].  With q[4]=8 the page-8 SET payload
at packet[14..15] is outside the forwarded range.  W229 accepts a declared
length of 16 for this relayed SET, and the driver emits it.
"""
from test227 import *
import recipe228
import recipe229
import recipe230


def driver_packet(length, flags, fps, nonce=0x12345678):
    h = bytearray(64)
    h[2] = 2                    # relay target
    h[3] = length
    h[4] = 1
    h[5] = 0x16
    h[7] = 0x7a
    h[8:12] = struct.pack('<I', nonce)
    h[12:14] = struct.pack('<H', 0x7f58)
    h[14] = flags
    h[15] = fps
    return bytes(h)


def relay(h):
    """Model the receiver trim before RF forwarding, then zero-fill."""
    length = h[3]
    if not 1 <= length <= 63:
        raise ValueError('relay length')
    last = 0
    for index in range(1, length + 1):
        if h[index]:
            last = index
    forwarded = h[:min(64, last + 6)]
    return forwarded + bytes(64 - len(forwarded))


def read_words(m):
    r = call(m, getpkt(8))
    assert r[0] == 0xa0
    return struct.unpack('<12I', r[16:64])


def run(image, length, flags, fps, nonce=0x12345678):
    with Arm(image, layout=S.LAYOUT) as m:
        init_hw(m)
        r = call(m, relay(driver_packet(length, flags, fps, nonce)))
        w = read_words(m)
        return r[0], w[0] & 0xff, (w[0] >> 8) & 0xff, w


def main():
    b228, old = recipe228.build()
    b229, new = recipe229.build()
    b230, latest = recipe230.build()
    # flags: ForceFPS | downshift-fix | smoothing-fix, fps id 8/high-DPI 2.
    flags, fps = 0x02 | 0x04 | 0x20, 8 | (2 << 4)
    assert run(old, 8, flags, fps)[:3] == (0xa0, 0, 0)
    assert run(new, 8, flags, fps)[:3] == (0xa0, 0, 0)
    assert run(new, 16, flags, fps)[:3] == (0xa0, flags, fps)
    # Declared length 16 preserves zero payload bytes because the magic byte
    # keeps forwarding alive; no dependency on random nonce bytes.
    for f, p, nonce in ((0, 0, 0x12345678), (0, 0, 0x00000078),
                        (0x26, 0, 0x12000000), (0x42, 0x28, 0x00000001)):
        assert run(new, 16, f, p, nonce)[:3] == (0xa0, f, p)
    # W229 still rejects undeclared intermediate lengths and keeps GET schema.
    assert run(new, 10, flags, fps)[0] == 0xa3
    with Arm(new, layout=S.LAYOUT) as m:
        init_hw(m)
        r = call(m, getpkt(8))
        assert r[0] == 0xa0 and r[14:16] == struct.pack('<H', 0x229)
    assert run(latest, 16, flags, fps)[:3] == (0xa0, flags, fps)
    with Arm(latest, layout=S.LAYOUT) as m:
        init_hw(m)
        r = call(m, getpkt(8))
        assert r[0] == 0xa0 and r[14:16] == struct.pack('<H', 0x22A)
    print('PASS receiver-trimmed page-8: W228 loss reproduced; W229/W230 length 16 preserves flags/fps')


if __name__ == '__main__':
    main()
