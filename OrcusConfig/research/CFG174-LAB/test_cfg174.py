"""CFG174 source assertions + BarrierDelta model."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
src = (ROOT / 'h20-driver/SensorLockPage.cs').read_text(
    encoding='utf-8-sig')


def barrier_delta(first, last):
    return ((last >> 8) - (first >> 8)) & 255


# Model: epoch reset, saturation, zero, normal growth.
assert barrier_delta(200 << 8, 5 << 8) == 61
assert barrier_delta(0, 255 << 8) == 255
assert barrier_delta(7 << 8, 7 << 8) == 0
assert barrier_delta(10 << 8, 25 << 8) == 15
# Other word6 bytes (stall/probe) do not leak into the delta.
assert barrier_delta(0x123456, 0x123556) == 1

assert 'public static int BarrierDelta(int first,int last)' in src
assert 'return ((last>>8)-(first>>8))&255;' in src
# All three sampling paths use the masked helper; the old
# unmasked continuous expression is gone.
assert src.count('BarrierDelta(linkFirst[6],linkLast[6])') == 3
assert '((linkLast[6]>>8)&255)-((linkFirst[6]>>8)&255)' not in src
# Gate/adaptive display gated on barrier schema.
assert src.count('z.Schema>=0x25f') >= 3
# Keep-center note split at W274 schema.
assert 'st.Cfg.Schema>=0x256 ? "同向第 4 票起增益加 1，连续 12 拍无法判向时保留已学习中心 U（不重置）。"' in src
print('PASS cfg174: BarrierDelta model + masked display in '
      'continuous/gate/adaptive sampling + keep-center note')
