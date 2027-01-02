# AUDIT293 results (offline only, no firmware change)

- W292 protocol 0x0267, pools 37B/8B unchanged.
- NEXT sequence model sweep 4032 cases clean:
  mode/phase/marker/pending-diff/poll-parity/TARGET
  extremes; adaptive phase3 marker capture, TARGET
  schedule, even-poll 07:42 write phase as modeled.
- Residuals: click ordering, probe receiver forwarding,
  exposure. Not zero-bug, no hardware validation.
