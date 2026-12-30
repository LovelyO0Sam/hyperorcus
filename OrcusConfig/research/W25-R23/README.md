# W25 / R23 ADDRESS-anchor experimental pair

Target: LAMZU ORCUS ZERO 37B0:0042 and Crystal 8K receiver 37B0:0036, original 0.0.1.9 baseline. ONLY test this matched pair. No automatic flashing. The experiment is disabled at startup, session-only. Physical acceptance and latency are NOT verified.

1. Keep the recovery ZIP available. Disable prior experiment, then verify ordinary input.
2. Manually install R23 RECEIVER-ONLY, then W25 MOUSE-ONLY via cable. Power cycle both.
3. With experiment disabled, verify movement, clicks, wheel and ordinary settings. Stop on any fault.
4. Wired: W25-Control.exe usb status; usb sense; usb status; usb off. Probe and track are optional experiments, not a guarantee of optical lock.
5. Wireless at 8 kHz: W25-Control.exe rf status; rf observe; rf status; rf off. Only if this is stable, optionally test rf pll 64 3 or rf track. Recheck status after each request. Do not poll status continuously.
6. If tracking pauses, motion freezes, fault is nonzero or recovery fails, stop and follow RECOVERY.md.

R23 uses the original radio ADDRESS -> TIMER020 CLEAR hardware route (1 MHz native timer). Only after native CRCSTATUS/RXMATCH and new-packet acceptance, an eligible empty ACK snapshots the existing TIMER020 CAPTURE5 and brackets it with GRTC low-counter reads. Zero or >64 us captured timer values, a >2 us GRTC bracket, invalid initial GRTC, invalid phase, old packets and ordinary queue priority suppress experimental feedback. No new DPPI channels, subscription changes or cross-core resource writes. One additional CAPTURE5 task only on eligible new tagged ACKs. Native setup is verified statically; active hardware routing and physical timer granularity are NOT verified by the emulator. R23's DD marker carries an ADDRESS-derived phase; W25 adds a fixed 24 us reference convention (mod 125), not a measured delay, to retain approximately comparable PLL targets. Old DA/DC/D8 tags are rejected. DB is an offline-only comparison, not emitted by R23. Feedback may be emitted every other microframe; ordinary data always wins.

SOF timebase remains IRQ-derived DSTS.SOFFN + GRTC lower envelope, NOT a dedicated hardware SOF event. No changes to CPUAPP or secure resource configuration. P0.08's motion-related transition is not yet proven optical exposure feedback. No claim of full SensorLock. The report includes native instruction replay, synthetic timing and fault cases, not actual physical latency. Wired sensor timings (46 / 50 / 56 / 91 / 96 / 106 us) and guarded U correction/restore are inherited from W24.

