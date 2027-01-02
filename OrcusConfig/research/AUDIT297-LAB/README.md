# AUDIT297 — adaptive closed-loop drift simulation (no firmware change)

Pure-test generation on W292 (protocol 0x0267, pools
37B/8B). Drives actual edge281/edge276 code in a
closed loop: marker early/late patterns generated
from center vs true U each beat, state persistent.

- Temperature drift true U 91 -> 95.5 (+5%) -> 86.5
  (-5%) over 80000 beats, gain2/run24: center tracks
  91->96->86, max tracking error 1.0 U after warmup.
- Steps to U80/85/100/105 acquire exactly.
- Gain0 center fixed at seed under votes.
- Threshold 248 still acquires step to 95.
- Stale bursts (kind0 every 10th) + 500-beat silence:
  keep-center holds, re-acquires to 94.
- U/center/TARGET bounded every beat.

Marker generation is a model, not sensor physics;
exposure remains unmeasured. Not zero-bug.
