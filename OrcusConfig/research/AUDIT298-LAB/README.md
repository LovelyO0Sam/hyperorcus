# AUDIT298 — producer/consumer queue integration (no firmware change)

Pure-test generation on W292 (protocol 0x0267, pools
37B/8B). Random integration model vs actual
idle282/enqueue289/merge284/dequeue276 code: 24000
produce/consume ops across gate x probe combinations,
sample kinds motion/empty/lift/motion+lift, XY
extremes incl. ssat boundaries. Depth invariant,
first/spare contents via consumer output, merge/
barrier/probe counters match the model every op.
Barrier saturates at 255 and stays; probe fires only
continuous+enabled+depth0+empty.

Click/wheel ordering against merged reports remains
the hardware residual (AUDIT291 method). Not zero-bug.
