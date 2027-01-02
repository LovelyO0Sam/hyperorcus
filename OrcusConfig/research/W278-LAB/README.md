# W278 — PureSync-style shutter gate (protocol 0x0259)

W278 adds an optional PureSync-style gate mode on top of the W277
adaptive frame-sync build. It is **off by default** and has **not**
been verified on real hardware yet.

## Principle and provenance

The gate follows the PureSync "Locked" principle (PureSync is
MIT-licensed; no PureSync code is copied here, only the operating
principle): run the sensor frame rate slightly above the poll rate
and gate the shutter once per poll — `07:40=0x41` closes after the
motion read, `07:40=0x40` releases a fixed lead before the next
read, pinning the frame phase to the poll.

The timing constants are **not** copied from PureSync. PureSync's
57 µs lead does not hold on Orcus: W234 measured on this sensor
that `07:40=0x41` pauses frame updates and `07:40=0x40` restarts
the frame engine, with release-to-first-frame-complete latency
L ≈ 100–105 µs (observed spread ≈96–156 µs). The lead must
therefore be ≈ L.

## Timing (16 MHz phase chain, period 1997 ticks, motion read CC0=32)

| Event | Compare | Tick | Note |
|---|---|---|---|
| Motion read | CC0 | 32 | unchanged |
| Close `07:40=0x41` | CC4 | 288 (18 µs) | after read END (~169) + publish guard |
| Release `07:40=0x40` | CC3 | 400 (25 µs) | lead to next CC0 = 1997+32−400 = 1629 ticks = 101.8 µs ≈ L |

Engineering deviations from the original design draft, both
deliberate:

1. Close at tick 288, not ~200. The motion-read END model ends
   around tick 169 and the publish guard adds +48 ticks, so a
   200-tick close would usually already be expired when published.
   288 is the pause point validated in W243, 119 ticks after END.
2. Segment roles are swapped versus the draft: close uses the
   early-marker segment CC4, release uses CC3. The timing is
   identical and the ordinary NEXT chain `2 -> 3 -> 0` is reused
   unchanged, so no new compare segment is needed.

## Mode encoding (no wire-format change)

Reuses the existing configuration bits (gate = HW+125 bit7,
adaptive = HW+126 bit7):

- gate=1, adaptive=0 → PureSync gate mode (new)
- gate=1, adaptive=1 → W277 adaptive marker/vote behavior
- both 0 → legacy continuous mode

Gate mode keeps every other variable fixed: U is forced to the
seed 91 by the driver, voting state is frozen and preserved,
marker reads are skipped (phase2/3 carry the close/release writes
instead), and `06:53` is untouched. The gate flag is written only
by the configuration path; the per-poll chain only reads it.

Late handling: if the guard finds a gate segment already expired
(`now+48` past the compare), that write is skipped for the beat
and counted, never hard-sent. A late close skips the release too
(chain returns to phase0); a late release leaves the sensor paused
until the next beat's release. Recovery uses the existing
chain/stale/watchdog paths.

## Counters (existing page8 readout, no delivery change)

- Close schedules issued: HW+116 (driver `words[4]`), counted in
  the gate wrapper each poll. This slot was the adaptive late-vote
  total, frozen in gate mode.
- Releases completed: HW+76 (driver `words[7]`), the ordinary
  NEXT phase3 END count.
- Skips/late: HW+82 (driver `DeadlineSkips(words[8])`).

`close − release − skip` exposes beats whose close was scheduled
but whose release never completed.

## Build / test

```
.venv/bin/python build278.py
.venv/bin/python test_events278.py
```

Pool after build: total 32 B free, max contiguous 12 B (W277 was
94 B / 64 B). The grown blocks fragment every pool below the
merged 32 B dispatcher block, so `hw167_b2` is split into feed
tail / route head / body3 check for W278 only, allocated
smallest-fragment-first. Historical images W253/W269/W274/W276/
W277 rebuild byte-identical.

W279 (driver-adjustable lead) was evaluated and deferred: with
only 12 B max contiguous pool left, an adjustable compare value
does not fit without another reclaim round.
