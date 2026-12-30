"""W229: W228 A/B pulse modes plus receiver-safe wireless page-8 SET."""
from test228 import *
from test_wireless_cfg import driver_packet, relay, read_words
import recipe229


def check_wireless(im, schema):
    nonces = (0x12345678,) if schema == 0x228 else (0x12345678, 0x12345678,
                                                     0x12000000, 0x00000078)
    for flags, fps, nonce in zip((0x02 | 0x04 | 0x20, 0x00, 0x26, 0x42),
                                 (8 | (2 << 4), 0x00, 0x00, 0x28), nonces):
        with Arm(im, layout=S.LAYOUT) as m:
            init_hw(m)
            length = 16 if schema == 0x229 else 8
            r = call(m, relay(driver_packet(length, flags, fps, nonce)))
            w = read_words(m)
            if schema == 0x229:
                assert r[0] == 0xa0
                assert (w[0] & 0xff, (w[0] >> 8) & 0xff) == (flags, fps)
            else:
                # Existing W227/W228 cannot see the two payload bytes through
                # the receiver relay; the new driver refuses instead of writing.
                assert r[0] == 0xa0 and (w[0] & 0xff, (w[0] >> 8) & 0xff) == (0, 0)
    # W229 still rejects an undeclared length other than the two valid ones.
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m)
        r = call(m, relay(driver_packet(10, 0x26, 8)))
        assert r[0] == (0xa3 if schema == 0x229 else 0xa3)


if __name__ == '__main__':
    from pair import Image
    b, im = recipe229.build()
    assert Image(Path('W229.hex')).mem == im.mem
    assert Image(Path('W228.hex')).mem == recipe228.build()[1].mem
    assert Image(Path('W227.hex')).mem == recipe227.build()[1].mem
    # A/B behavior and all 15 profiles stay bit-identical to W228.
    for flags, fps in [(0, 0)] + [(2, k) for k in range(13)] + [(0xa6, 0x4c)]:
        a, sa = sample(b, im, flags, fps)
        z, sz = sample(b, im, flags | 1, fps)
        assert sa == sz and [i for i in range(20) if a[i] != z[i]] == [0, 5, 15]
        assert a[0] == (32, b'\xc0A') and z[0] == (32, b'\xc0@')
        assert z[1] == (416, b'\xc0@')
        assert a[10][1] == a[11][1] == b'\xff\x07'
    check_wireless(im, 0x229)
    check_wireless(Image(Path('W228.hex')), 0x228)
    regression(im)
    assert all(dict(exercise(recipe229.build)).values())
    sensor(im, 0x229)
    for fn in (stock_apply, smooth_apply, combined_apply, smooth_fail):
        fn(b, im)
    clocks(im, Image(Path('previous/W222.hex')), clock320.MOUSE)
    test210.main(recipe229.build, 'W229.hex', 'test229.json')
