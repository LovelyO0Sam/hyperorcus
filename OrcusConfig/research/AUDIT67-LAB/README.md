# PureSync items 6/7 — audit conclusions (skip, do not force)

No firmware or configurator change. W284 / configurator 1.68
stand. This records why items 6 and 7 are not ported now and
what would reopen them. Not a zero-bug claim.

## 6 — wheel check / middle-button debounce: SKIP

- Wheel and buttons run on the stock path (fifo.py W223
  note); the sample record carries no wheel/button state and
  the repo documents no wheel-state RAM source to validate
  or debounce against.
- A shared per-profile debounce (0–15 ms) already exists,
  with SPDT presets 0/2/4 ms on the Buttons page. A second
  firmware layer would add its full window on top
  (double delay) with no reported symptom to fix — that
  violates "no symptom, no default change".
- LegacyFlags bits are full (disable/downshift/idle probe/
  smoothfix/deadzone); a new default-off switch has no bit
  and the persisted record format is risky to extend.
- Reopen if: a wheel/middle symptom is observed on hardware,
  a wheel-state source is identified, or a switch bit frees
  up.

## 7 — Raw Q16 flattening: SKIP

- The repo has no Raw Q16 definition to port; sensor XY is
  integer s16 per 125 µs tick, so there is no fractional
  remainder to spread. Flattening would need new state, a
  switch bit (none free), and would change feel by delaying
  part of each count across ticks.
- The saturation it might address is not reachable in
  practice: 40k CPI at 20 m/s is ~3.9k counts/tick, and
  ssat saturation via merging needs >30 merged ticks
  (>3.75 ms consumer stall) at 5 m/s — a stall that big is
  already a watchdog event, not a flattening case
  (`test_audit67.py`).
- Reopen if: a fractional-count source appears, merge
  counters show saturation-adjacent values in the field, or
  a switch bit + pool space free up.
