# W93 First recorded abort / session reset diagnostic (EXPERIMENTAL)

ORCUS ZERO H20 wired mouse only, 37B0:0042. W93 is the historical W92/W63 separate gate bench, not a W86 daily-firmware upgrade and not a receiver image. No automatic flashing or hardware test. Default off. No optical evidence.

The W92 real zero-frame fault is ambiguous. W93 retains the first recorded abort snapshot (owner, stage, prior transfer done, expected bytes) in the existing abort-status word, after the original compare interrupt is disabled; acquisition watchdog latches the original fault first, then records 255 if the trace is empty. No new RAM or resource permissions, no relaxed safety gate, no timing compare changes. This is a snapshot of software state, not a uniquely causal physical diagnosis. Unknown paths can leave trace zero. No physical timing or interruption-race proof.

Six early injected conditions generate distinct snapshots; one-frame explicit-stop/restart shows stale W92 frame count and clean W93 count; successful W93 budget remains 32 frames and both ABBA histograms contain 16 observations. Existing diagnostics, SPI recovery and normal/report regression tests pass offline. No additional register writes or receiver edits.

`GateBench93.exe selftest` is offline. `status` reads the matching W93 schema only; the experimental start remains a separately authorized manual opt-in, with fault and ownership gates intact, no repeated start. The new trace cannot establish true optical exposure phase. Do not claim sensor lock. Do not flash until user explicitly approves the experimental image and recovery conditions; independent physical rescue is not verified. Rollback is W86 (last verified before W92) or W81 / original stock.
