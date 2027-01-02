"""AUDIT443 DeliverySummary gate boundaries.

Constants extracted from SensorLockPage.cs bind a
Python mirror of DeliverySummary: mode byte must be
3, config word (w10>>8) stable, seconds in (0,7)
exclusive (NaN rejected by the negated comparison),
reads 1..60000, decode<=reads+2, calls<=decode+9,
wrap<=reads+1, reset<=60000, all deltas uint32 wrap;
ok/busy are u16-wrapped halves of w11. Boundary
grid exact. Driver exe not compiled locally (no csc).
"""
import math
import re
from pathlib import Path

LAB = Path(__file__).resolve().parent
page = (LAB.parent.parent / 'h20-driver' /
        'SensorLockPage.cs').read_text(encoding='utf-8-sig')
body = page[page.index('public static string DeliverySummary'):]
body = body[:body.index('async void MeasureR1')]
for needle in ('(first[0]&255)!=3', '(first[10]>>8)!=(last[10]>>8)',
               '!(seconds>0 && seconds<7)', 'reads>60000',
               'decode>reads+2', 'calls>decode+9',
               'wrap>reads+1', 'reset>60000',
               '(last[11]-first[11])&65535'):
    assert needle in body, needle


def summary(first, last, seconds, rf=True):
    if first is None or last is None or len(first) != 12 \
            or len(last) != 12 or (first[0] & 255) != 3 \
            or (last[0] & 255) != 3 \
            or (first[10] >> 8) != (last[10] >> 8) \
            or not (seconds > 0 and seconds < 7):
        raise IOError('config changed')
    d = lambda k: (last[k] - first[k]) & 0xFFFFFFFF
    reads, decode, calls, wrap, reset = d(1), d(2), d(3), d(4), d(5)
    if reads == 0 or reads > 60000 or decode > reads + 2 \
            or calls > decode + 9 or wrap > reads + 1 \
            or reset > 60000:
        raise IOError('counter anomaly')
    ok = (last[11] - first[11]) & 65535
    busy = ((last[11] >> 16) - (first[11] >> 16)) & 65535
    return reads, decode, calls, wrap, reset, ok, busy


def words(mode=3, reads=16000, decode=None, calls=None,
          wrap=0, reset=0, cfg=0x1234, w11=0):
    decode = reads if decode is None else decode
    calls = decode if calls is None else calls
    w = [0] * 12
    w[0] = mode
    w[1], w[2], w[3], w[4], w[5] = reads, decode, calls, wrap, reset
    w[10] = cfg << 8
    w[11] = w11
    return w


def rejects(first, last, seconds=2.0):
    try:
        summary(first, last, seconds)
    except IOError:
        return True
    return False


def main():
    base = words(reads=0, decode=0, calls=0)
    # Seconds boundaries incl NaN/inf.
    for sec, ok in [(0, False), (-1, False), (7, False),
                    (6.999, True), (0.001, True),
                    (math.nan, False), (math.inf, False)]:
        assert rejects(base, words(), sec) == (not ok), sec
    # Mode/config stability.
    assert rejects(words(mode=2, reads=0), words())
    assert rejects(base, words(mode=0))
    assert rejects(base, words(cfg=0x1235))
    assert not rejects(base, words(cfg=0x1234))
    # Counter limit edges.
    assert rejects(base, words(reads=0, decode=0, calls=0))
    assert not rejects(base, words(reads=60000))
    assert rejects(base, words(reads=60001))
    assert not rejects(base, words(decode=16002, calls=16002))
    assert rejects(base, words(decode=16003, calls=16003))
    assert not rejects(base, words(calls=16009))
    assert rejects(base, words(calls=16010))
    assert not rejects(base, words(wrap=16001))
    assert rejects(base, words(wrap=16002))
    assert not rejects(base, words(reset=60000))
    assert rejects(base, words(reset=60001))
    # uint32 wrap deltas: counters near 2^32.
    first = words(reads=0xFFFFFFF0, decode=0xFFFFFFF0,
                  calls=0xFFFFFFF0, w11=0xFFFEFFFE)
    last = words(reads=0xFFFFFFF0 + 16000, w11=0x00010001)
    last = [x & 0xFFFFFFFF for x in last]
    # Signed C# ints: mirror uses unsigned storage here;
    # deltas identical modulo 2^32.
    got = summary(first, last, 2.0)
    assert got[:5] == (16000, 16000, 16000, 0, 0), got
    assert got[5] == 3 and got[6] == 3, got
    # Null/length guards.
    assert rejects(None, words())
    assert rejects(base, words()[:11])
    print('PASS DeliverySummary boundaries exact '
          '(seconds/mode/config/counter edges/wrap)')


if __name__ == '__main__':
    main()
