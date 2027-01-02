# Configurator 1.62 — offline verification

Environment: Linux, no Windows csc / dotnet / mono, so
`OrcusH20Config-1.62.exe` was **not** compiled here and nothing was
run against a real device. Claims below are source/model level only.

## Ran

- `h20-driver/test_autorecovery162.py` — PASS.
  - 14 source assertions (schema/profile gates, fault-schema refusal,
    0x234 exclusion, dirty suspension, notify-only default, VID
    filter, log cap, capture-on-apply only, factory-reset clear,
    build list). Constants (attempts/debounce/backoff/cooldown/caps)
    are parsed from `AutoRecovery.cs` so the model cannot drift.
  - 10 engine scenarios against a transition-for-transition mirror of
    `AutoRecoveryEngine`: duplicate wake coalescing; plug bounce
    cancel + single restore; device absent → 1/2/4/8/16 s backoff →
    give up, no loop; schema refusal terminal; mid-restore removal
    abort without burning attempts + bounce-storm cap; drift
    notify-only throttling; drift auto-apply cooldown; disabled /
    no-snapshot inert; dirty postpone bounded then dropped;
    transient failures then success.
- Brace/paren balance and C#5-syntax scan of `AutoRecovery.cs`
  (no `?.`, interpolation, `nameof`, `out var`) — clean.
- Diff review: existing files change by +5/+1/+3 lines (ctor init,
  capture-on-apply, factory-reset clear, controls hook, build list);
  no firmware source touched, W280 hex untouched.

## Not run (needs Windows / hardware)

- `build_driver.py --v162` compile and `test_autorecovery162.ps1`
  reflection tests against the real engine (wake coalesce, NotFound
  give-up, refusal terminal, drift throttle, snapshot round-trip,
  fault-schema flag).
- Real sleep/wake, unplug/replug (wired + receiver), drift after
  manual change, and UI layout of the new SensorLock-tab row.
