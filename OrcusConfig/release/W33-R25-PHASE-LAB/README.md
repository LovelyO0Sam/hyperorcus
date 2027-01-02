# W33 / R25 ADDRESS-anchor experimental pair

Target: LAMZU ORCUS ZERO 37B0:0042 and Crystal 8K receiver 37B0:0036, original 0.0.1.9 baseline. ONLY test this matched pair. No automatic flashing. The experiment is disabled at startup, session-only. Physical acceptance and latency are NOT verified.

1. Keep the recovery ZIP available. Disable prior experiment, then verify ordinary input.
2. Manually install R25 RECEIVER-ONLY, then W33 MOUSE-ONLY via cable. Power cycle both.
3. With experiment disabled, verify movement, clicks, wheel and ordinary settings. Stop on any fault.
4. Wired: W33-Control.exe usb status; usb sense; usb status; usb off. Probe and track are optional experiments, not a guarantee of optical lock.
5. Wireless at 8 kHz: W33-Control.exe rf status; rf observe; rf status; rf off. Only if this is stable, optionally test rf pll 64 3 or rf track. Recheck status after each request. Do not poll status continuously.
6. If tracking pauses, motion freezes, fault is nonzero or recovery fails, stop and follow RECOVERY.md.

R25 uses the original radio ADDRESS -> TIMER020 CLEAR hardware route (1 MHz native timer). Only after native CRCSTATUS/RXMATCH and new-packet acceptance, an eligible empty ACK snapshots the existing TIMER020 CAPTURE5 and brackets it with GRTC low-counter reads. <8 or >64 us captured timer values, a >2 us GRTC bracket, invalid initial GRTC, invalid phase, old packets and ordinary queue priority suppress experimental feedback. No new DPPI channels, subscription changes or cross-core resource writes. One additional CAPTURE5 task only on eligible new tagged ACKs. Native setup is verified statically; active hardware routing and physical timer granularity are NOT verified by the emulator. R25's DE marker carries ADDRESS+8 us; W31 adds a fixed 16 us reference convention (mod 125), not a measured delay, to retain approximately comparable PLL targets. Old DA/DC/DD/D8 tags are rejected. DB is an offline-only comparison, not emitted by R25. Feedback may be emitted every other microframe; ordinary data always wins.

SOF timebase remains IRQ-derived DSTS.SOFFN + GRTC lower envelope, NOT a dedicated hardware SOF event. No changes to CPUAPP or secure resource configuration. P0.08's motion-related transition is not yet proven optical exposure feedback. No claim of full SensorLock. The report includes native instruction replay, synthetic timing and fault cases, not actual physical latency. Wired sensor timings (46 / 50 / 56 / 91 / 96 / 106 us) and guarded U correction/restore are inherited from W25.


W31 avoids treating repeated surface quality in valid stationary zero-motion frames as sensor freeze. A nonzero idle marker still prevents MOTION-window correction. Invalid status, transfer length, late SPI and active-motion flatline faults retain recovery. Physical latency has not been measured.

W31 adds a one-shot sensor pulse commit guard, mutual exclusion with the RF PLL actuation, two-sample phase reference reacquisition, and immediate invalidation at 16 missing slots. Track counts only committed U pulses. Probe counts recommendations. R25 receiver firmware is unchanged; if already using R25, install only W33 mouse. No optical exposure lock or latency claim.

W31 moves the overlapping 8-byte DMA result with two aligned loads, one aligned word store and four byte stores. Instruction differential confirms unchanged native motion/fault output and reduced CPU instructions; no physical latency measurement.

W31 immediately invalidates an old RF reference, source, vote and local lead on an observed invalid radio state. The same state is checked at feedback acceptance and actual sensor control write. A claimed pulse remains mutually exclusive until the timer completes. No new radio/DPPI registers are written. R25 retains the ADDRESS feedback format.

W31 verifies timer readiness and transport ownership at valid DMA completion. A late-but-complete valid sample is posted once, then the experiment restores instead of counting that sample as a timely phase observation. Raw sum is a second health hint alongside SQUAL; it is not a frame counter. R25 retains the ADDRESS feedback format. Extra CPU guard instructions trade a small theoretical cost for deterministic timeout behavior; actual latency is unmeasured.

R25 packs the low 23 GRTC bits, validity and 8-bit frame tag into one aligned 32-bit store. This avoids a torn SOF timestamp/frame pair and increases the stale-alias interval from 32.768 ms to 8.388608 s. Native timer startup clears the entire word. Twelve previously aliased stale cases reject in the real Thumb replay. The remaining modulo alias after 8.388608 s without SOF or native reset is explicitly reproduced and not claimed fixed. No physical exposure timestamp or actual latency is proved. Radio feedback DE and R25 are unchanged.

R25 packs the low 23 GRTC bits, validity and 8-bit frame tag into one aligned 32-bit store. This avoids a torn SOF timestamp/frame pair and increases the stale-alias interval from 32.768 ms to 8.388608 s. Native timer startup clears the entire word. Twelve previously aliased stale cases reject in the real Thumb replay. The remaining modulo alias after 8.388608 s without SOF or native reset is explicitly reproduced and not claimed fixed. No physical exposure timestamp or actual latency is proved. Radio feedback DE and R25 are unchanged.

W31 accounts a valid, non-lifted, qualified final motion sample once before restoring if the sensor normal-mode bit clears. Corrupt observations, short DMA, low quality and lifted samples remain rejected. R25 receiver and its timestamp limitation are unchanged. The two-register gate schedule remains unchanged; the additional U-pulse detector is still experimental, not a verified optical phase actuator.

W32 writes the same two dummy words earlier while preparing the owned single-byte read. Native stages retain the same timer compare values. It checks the address-END state as packed words, removes a redundant middle transport comparison while retaining both boundary checks, and moves timing/gap validation after DMA descriptor setup. A pending period event, changed transport, fault or deadline violation before final commit rejects the read and restores. This eliminates the reproduced W31 late-start race during descriptor setup, but the small CPU/MMIO tail after the final capture is not a pure hardware trigger. No physical timing measurement or optical lock claim.

W33 protects only the final validation, time capture and START against competing configurable software interrupts. It preserves entry PRIMASK on every path; no spin, call or physical timing claim. The real Thumb tests execute at most 31 masked instructions when entering unmasked, with actual MMIO duration unknown. This prevents an IRQ from invalidating the validated state before START; it is not a pure hardware trigger and cannot guarantee absence of hardware latency or NMI. The existing R25 receiver is unchanged.
