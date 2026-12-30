# W30 / R24 ADDRESS-anchor experimental pair

Target: LAMZU ORCUS ZERO 37B0:0042 and Crystal 8K receiver 37B0:0036, original 0.0.1.9 baseline. ONLY test this matched pair. No automatic flashing. The experiment is disabled at startup, session-only. Physical acceptance and latency are NOT verified.

1. Keep the recovery ZIP available. Disable prior experiment, then verify ordinary input.
2. Manually install R24 RECEIVER-ONLY, then W30 MOUSE-ONLY via cable. Power cycle both.
3. With experiment disabled, verify movement, clicks, wheel and ordinary settings. Stop on any fault.
4. Wired: W30-Control.exe usb status; usb sense; usb status; usb off. Probe and track are optional experiments, not a guarantee of optical lock.
5. Wireless at 8 kHz: W30-Control.exe rf status; rf observe; rf status; rf off. Only if this is stable, optionally test rf pll 64 3 or rf track. Recheck status after each request. Do not poll status continuously.
6. If tracking pauses, motion freezes, fault is nonzero or recovery fails, stop and follow RECOVERY.md.

R24 uses the original radio ADDRESS -> TIMER020 CLEAR hardware route (1 MHz native timer). Only after native CRCSTATUS/RXMATCH and new-packet acceptance, an eligible empty ACK snapshots the existing TIMER020 CAPTURE5 and brackets it with GRTC low-counter reads. <8 or >64 us captured timer values, a >2 us GRTC bracket, invalid initial GRTC, invalid phase, old packets and ordinary queue priority suppress experimental feedback. No new DPPI channels, subscription changes or cross-core resource writes. One additional CAPTURE5 task only on eligible new tagged ACKs. Native setup is verified statically; active hardware routing and physical timer granularity are NOT verified by the emulator. R24's DE marker carries ADDRESS+8 us; W30 adds a fixed 16 us reference convention (mod 125), not a measured delay, to retain approximately comparable PLL targets. Old DA/DC/DD/D8 tags are rejected. DB is an offline-only comparison, not emitted by R24. Feedback may be emitted every other microframe; ordinary data always wins.

SOF timebase remains IRQ-derived DSTS.SOFFN + GRTC lower envelope, NOT a dedicated hardware SOF event. No changes to CPUAPP or secure resource configuration. P0.08's motion-related transition is not yet proven optical exposure feedback. No claim of full SensorLock. The report includes native instruction replay, synthetic timing and fault cases, not actual physical latency. Wired sensor timings (46 / 50 / 56 / 91 / 96 / 106 us) and guarded U correction/restore are inherited from W25.


W30 avoids treating repeated surface quality in valid stationary zero-motion frames as sensor freeze. A nonzero idle marker still prevents MOTION-window correction. Invalid status, transfer length, late SPI and active-motion flatline faults retain recovery. Physical latency has not been measured.

W30 adds a one-shot sensor pulse commit guard, mutual exclusion with the RF PLL actuation, two-sample phase reference reacquisition, and immediate invalidation at 16 missing slots. Track counts only committed U pulses. Probe counts recommendations. R24 is unchanged and compatible; a receiver already on R24 does not need a reflash. No optical exposure lock or latency claim.

W30 moves the overlapping 8-byte DMA result with two aligned loads, one aligned word store and four byte stores. Instruction differential confirms unchanged native motion/fault output and reduced CPU instructions; no physical latency measurement.

W30 immediately invalidates an old RF reference, source, vote and local lead on an observed invalid radio state. The same state is checked at feedback acceptance and actual sensor control write. A claimed pulse remains mutually exclusive until the timer completes. No new radio/DPPI registers are written. R24 remains unchanged.

W30 verifies timer readiness and transport ownership at valid DMA completion. A late-but-complete valid sample is posted once, then the experiment restores instead of counting that sample as a timely phase observation. Raw sum is a second health hint alongside SQUAL; it is not a frame counter. R24 receiver remains unchanged. Extra CPU guard instructions trade a small theoretical cost for deterministic timeout behavior; actual latency is unmeasured.
