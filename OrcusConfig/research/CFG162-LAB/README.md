# Configurator 1.62 — automatic recovery (W280 firmware unchanged)

Pure host-side generation: protocol stays `0x025b`, no firmware image,
no code-pool cost. Implements item ① of the PureSync portable list
(configurator auto-recovery suite). **Not verified on real hardware**;
the configurator exe cannot be built on this machine (no Windows csc),
so verification is source-level plus an offline logic model — see
RESULTS.md. Build on Windows with `build_driver.py --v162`
(produces `OrcusH20Config-1.62.exe`), then run
`test_autorecovery162.ps1`.

## What it does

- **Desired snapshot**: every successful APPLY (after full readback
  verification) captures the device-confirmed configuration — schema,
  profile, polling, SensorLock params/mode (or pre-R1 flags) — to
  `%AppData%\OrcusH20Config\desired-config.txt`. Factory reset clears
  it. Schema `0x234` keeps its existing W239 preset mechanism and is
  not captured.
- **Wake recovery**: `WM_POWERBROADCAST` resume (automatic + suspend)
  schedules a restore incident.
- **Hot-plug**: `RegisterDeviceNotification` on the HID interface
  class; arrival/removal filtered by `VID_37B0` in the device path so
  other HID devices do not trigger it. Configurator startup with a
  snapshot also verifies once (covers replug while it was closed).
- **Restore execution** reopens the device, then refuses without
  writing unless schema and profile match the snapshot exactly.
  Adaptive mode on W276–W279 (`0x257`–`0x25a`, guard INVSTATE fault)
  is refused outright. If state already matches, no writes at all.
  Otherwise the APPLY order is replayed: SensorStop → confirm idle →
  polling fix (only if lock desired and not 8000 Hz) → param write →
  SensorArm → readback verify. It never flashes firmware.
- **Drift detection**: every 30 s (connected, no unapplied edits, not
  sampling, window not minimized) the sensor page is read and compared
  with the snapshot. Default is notify-only (status line + log,
  throttled to once per 5 min). Opt-in "漂移自动重下发" re-applies
  with a 5-minute cooldown. Manual changes go through APPLY, which
  updates the snapshot, so drift handling never fights the user;
  unapplied UI edits suspend recovery (bounded postpone, then drop).
- **Bounds**: duplicate wake/arrival events coalesce (800 ms
  debounce); failures retry at most 5 attempts with 1/2/4/8/16 s
  backoff, then give up with a status message; plug-bounce aborts are
  capped at 10 per incident; removal before the restore fires cancels
  it (next arrival starts fresh). Counters (restored/verified/failed/
  drift) show on the SensorLock tab; incidents append to
  `%AppData%\OrcusH20Config\autorecovery.log` (rotated at 256 KB).
  Both features have checkboxes on the SensorLock tab (auto-restore
  default on, drift auto-apply default off), persisted in
  `autorecovery.txt`.

## Known limits

- Restore runs synchronously on the UI thread like APPLY; a removal
  mid-restore surfaces as an HID failure and bounded retry rather
  than a clean abort (the abort flag is best-effort).
- Wireless mouse sleep/wake produces no USB event on the receiver;
  the 30 s drift check is the cover for that path.
- Wireless param rewrite on old firmware (R1 < W237, pre-R1 < W229)
  is refused with a "connect cable" message instead of retrying.
- Not hardware-verified: wake/hot-plug timing, receiver re-enumeration
  and drift behaviour all need a real-device pass.
