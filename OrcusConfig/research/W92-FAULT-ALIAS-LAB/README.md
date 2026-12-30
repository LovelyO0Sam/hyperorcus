# W92 fault alias after early termination

Real device at 19:02: eight status fields `[0,0,0,1,0,0,0,0]`, completed frames=0, all ABBA histogram bins zero. This does not uniquely identify the physical first-failure location. The six independent synthetic faults below each replay the exact W92 Thumb candidate and match the real exported summary after the modeled restoration:

| Synthetic failure | Gate transfers already started | Reported complete frames |
|---|---:|---:|
| No SOF acquisition (16 native boundaries) | 0 | 0 |
| First compare late | 0 | 0 |
| Second compare late | 1 | 0 |
| First observation late | 2 | 0 |
| First SPI completion late | 1 | 0 |
| Second SPI completion late | 2 | 0 |

All six restore the model's initial sensor state and timer period 115, and release ownership. That is evidence about software recovery under injected conditions, not physical sensor verification. No additional HID, MMIO, or flash access occurred. W92's exported fault bit is latched across successful recovery, status flags collapse disparate causes, and the host `Idle` predicate includes fault. Thus the later zero state does not independently confirm full physical restoration and zero completed frames does not prove that zero SPI transfers occurred. Do not use the same status to infer an exact missing SOF, late IRQ, or optical effect. Do not loosen the timing guard or replay the device experiment simply to force progress. Next instrumentation should preserve the first-fault reason before recovery (acquisition timeout vs late compare vs SPI completion; stage and timestamp age), leave all safety checks unchanged, differentiate quiescent-with-fault from fully clean idle in host reporting, and regression-test each failure path offline before proposing any further firmware upload.

Reproduce: `python -B first_frame_alias.py` (offline only). Six cases passed on 2026-12-27. See results.json.

## Completed 32-frame run and host repair

`budget_completion.py` proves that the nominal 32-frame budget ends with the SAME latched fault=1 as the six early-fault fixtures after synthetic restoration, although frames=32 and both ABBA histograms contain 16 counts. The original host incorrectly treats this expected terminal report as non-idle, polls until timeout, issues an unnecessary STOP, returns exit 1, and may suggest restarting. That does not explain the real zero-frame run, but is a distinct proven host bug.

`GateBench92Safe.exe` retains explicit opt-in and exact W92 version/transport checks, distinguishes clean idle, firmware-reported quiescence with latched fault and complete budget, and unresolved recovery. It never sends another STOP solely because a quiescent fault is latched; it rejects all new starts unless clean idle. A full ABBA budget requires exact 16+16 histogram counts and 32 completed frames. This is not a claimed physical exposure lock or verified physical restoration. Selftest passed 13 status/stop-gating checks without hardware. No firmware change, no new device operations. The current W92 real interface still cannot identify the first physical fault; do not repeat the experiment until new first-failure evidence is available.
