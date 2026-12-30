"""W230: A mode unchanged from W229; B slot becomes a true no-07:40-write control."""
from test228 import *
import recipe229
import recipe230


if __name__ == '__main__':
    from pair import Image
    b, im = recipe230.build()
    assert Image(Path('W230.hex')).mem == im.mem
    assert Image(Path('W229.hex')).mem == recipe229.build()[1].mem
    assert Image(Path('W228.hex')).mem == recipe228.build()[1].mem
    b229, im229 = recipe229.build()
    # A mode is bit-identical to W229 for every FPS/preset combination.
    for flags, fps in [(0, 0)] + [(2, k) for k in range(13)] + [(0xa6, 0x4c)]:
        a230, w230 = sample(b, im, flags, fps)
        a229, w229 = sample(b229, im229, flags, fps)
        assert a230 == a229 and w230 == w229
        # C mode replaces both 07:40 writes by reads of 07:40, leaving every
        # other SPI phase, length and DMA payload untouched.
        c, wc = sample(b, im, flags | 1, fps)
        assert c[0][1] == c[1][1] == b'\x40\x00'
        changed = [i for i, (x, y) in enumerate(zip(a230, c)) if x != y]
        assert set(changed) <= {0, 1, 5, 6, 15, 16}
        assert all(c[i][1] == b'\x40\x00' for i in changed)
        assert wc == w230
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m)
        r = call(m, getpkt(8))
        assert r[0] == 0xa0 and r[14:16] == struct.pack('<H', 0x022A)
    regression(im)
    assert all(dict(exercise(recipe230.build)).values())
    sensor(im, 0x22A)
    for fn in (stock_apply, smooth_apply, combined_apply, smooth_fail):
        fn(b, im)
    clocks(im, Image(Path('previous/W222.hex')), clock320.MOUSE)
    test210.main(recipe230.build, 'W230.hex', 'test230.json')
