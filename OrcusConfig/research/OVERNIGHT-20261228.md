# ORCUS overnight research — 2026-12-27/28 (SGT)
## Current state
W112 mouse is installed, OEM updater PASS / Update Finished / 100%, USB 0042 and 0036 normal, independently read schema 0x0112 at 00:04. Receiver unchanged. No active updater action or diagnostic. No claim that motion functionality, physical latency or exposure phase was measured while sleeping.
Recommended next test after waking: open release/W119-READONLY-MONITOR/OrcusMonitor119.exe, read W112 status, run 15-second local movement and five-button functional check. It uses local Windows events, not device latency. Then W118 is the preferred consolidated mouse-only release if current normal operation, target and rollback all confirm; compare functionality using same panel after. Do not label a software sample transition as exposure.
## Deliverables
- W108 passive sampling: 354/384 (~92.2%) points valid, 30 aperture misses, 32 windows accepted (6 full). Under old whole-window policy only 72 valid points in same log. No optical lock established.
- W112 installed: pre-CS SPI 112→108 emulated instructions; private type3 USB record init 70→6, real updater verified, 124 root tests + native differential/lifecycle suites. No claim of measured physical latency.
- W113 release: canceled queue receive no longer submits stale previous sample. Native 48/48 recovery, 512 unchanged normal cases. Not flashed; actual occurrence rate unknown.
- W118 consolidated release: W113 cancellation repair plus normal type2/button/status and segmented auxiliary private record init 70→6 instructions each. Same CS→START code path as W112, full differential tests and 124 root tests passed. Separate W112 recovery and stock. 33+6 file hashes independently checked. Not flashed.
  - release/W118-HOTPATH-QUEUE-WIRED/ORCUS-H20-W118-HOTPATH-QUEUE-MOUSE.exe
  - release/W118-HOTPATH-QUEUE-RECOVERY
  - EXE SHA256 1a93348149a7f7fdccd90d849e2e4bd24f0a62a678ba30611302de1d29c1b78a.
- W119 standalone read-only monitor: release/W119-READONLY-MONITOR/OrcusMonitor119.exe, works with W112 or W118. Independent 18-file manifest and fixture --test: 1149 assertions passed. Does not change settings, operate receiver or flash, opt-in read only.
## Unreleased research and real constraints
- W109: HyperDrako public optical reference can validate a phase proxy on that device, not ORCUS. ORCUS's known native sensor telemetry does not confirm the same meaning. W108 time uncertainty cannot distinguish 35/37 us.
- W110: stock status/motion data-ready, 6B normal callback and startup calibration are not verified per-frame observers; no new firmware.
- W114: private snapshot can deliver old data across sensor reset; stock priority ordering and existing state do not prove a universal epoch; no backlog candidate.
- W115: last calibration poll may indicate completion yet stock takes failure branch; physical vendor deadline is unknown, so offline only, excluded from release.
- W116: USB busy/queue source concurrency reproduced in injected native schedules; source identity and completion error are missing from application callback. Correction remains incomplete, excluded.
- W117: ordinary USB endpoint cancellation drains before deferred normal reconfiguration; not all indirect paths proven, busy field not a supported source marker. Do not claim injected interleavings are physically demonstrated, do not flash.
## SensorLock acceptance
Must demonstrate actual sensor frame timing relative to USB/RF and feedback recovery over mode/surface changes, not just timestamp of SPI / MOTION / report. Current DPPI3 and candidate capture channel permission on this board remain unverified; supported board configuration or vendor verified measurement needed. Continue evidence-led work; never alter unknown permission resources. All source/trace reports are in respective research folders. W120 external non-disassembly measurement research started separately.

## Update 02:12 SGT
- W120 external optical test plan: research/W120-LAB/EXTERNAL-OPTICAL-TEST-PLAN.md. For no-disassembly testing, external calibrated light detector can establish emission period only; same-clock high-speed USB analyzer is required to compare optical event phase to SOF. Independent exposure mapping from PixArt/LAMZU is still required. The plan contains four concrete vendor questions (not sent).
- W121 calibrated optical/USB analyzer: unit tests 38 independently passed. W122 host-count periodic alias falsification analyzer: 34 independently passed; all 8 existing ORCUS historical captures lack required independent speed and per-report bus timing. No optical confirmation. Both tools explicitly gate untrusted and synthetic input.
- W123 factory-only wired settings panel: release/W123-FACTORY-WIRED/OrcusFactory123.exe. 13 listed hashes independently checked, 576 native stock/W112/W118 handler transactions equivalent in replay, 130 mock checks. Normal DPI/rate/LOD/profile/sleep/flags; explicit manual one-setting write with strict state and readback. Physical outer HID/active profile persistence unverified; do not run unsupported settings or receiver operations. W119 remains separate read-only.
- W124 integrated evidence/freshness and lifecycle contract: 37 independently passed synthetic tests. No frame-feedback expiry/relock claim if source unknown, missing or stale; abstract rollback only. No physical actuator, register or firmware candidate. More models without device-specific exposure evidence are now redundant.

Current physical version remains W112. Preferred next candidate W118 folder and W112 fallback are ready. Only perform actual movement/button validation when awake. User-provided authorization to develop firmware is welcome; it is different from actual SoC peripheral ownership and documented sensor frame timing semantics. No hardware SensorLock/FrameSync has been verified.
