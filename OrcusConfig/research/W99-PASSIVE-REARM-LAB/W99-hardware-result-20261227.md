# W99 real-machine passive timing (2026-12-27 20:50 UTC+8)
Release EXE SHA256 62282ffd477f350f4860c7011e84eb2e62b7d36bc46b3087ab63479beb0c75f9
CPURAD HEX SHA256 a68764687ad8a55415908f9ab1710f16bae8342200d0760d9a188bacd791ecec
27 files verified; stock recipes96, ABI18, normal callbacks128, fallback509, queue416, rate5, phase864, control32+2, root124 and CLI selftest. Earlier independent prototype 192 start-path and 10 correlated callback cases also passed; those are not final physical measurements.
OEM updater W99 BOUNDED PASSIVE SPI WIRED PASS / Update Finished / 100%; 37B0:0042 and 37B0:0036 both OK, exact nonce-bound schema 0x0299, baseline counters zero and remaining=0. Only wired mouse updated. One authorized passive observation (16384 native start opportunities), no C041/C040 sensor gate writes, no timer adjustments, receiver unchanged.
Start time 20:50:23.475 local, final status at 20:50:25.558. Host elapsed ~2.083 s (not MCU time), exit0.
Final independently confirmed 20:50:25.630:
remaining_native_starts=0
callbacks=16383, motion6=16383, motion8=0
valid=255, rejected=0, min / LAST / max = 10 / 12 / 16 us
bins 0x03 (16-us bins, not full histogram). No mean or median available. Final budget 0 means callback instrumentation stops; last callback excluded by boundary. CLI Observe exit=0, independent Status exit=0. No repeat arm.
Raw: live99.log, final99.log. Software time from post-native START qualification to qualified native motion callback entry; clock is GRTC, not scope-probed TASKS_START, actual wire/photodiode exposure, nor end-to-end delay. 10–16 us measured for 6-data-byte native motion reads only; not 2-byte C041/C040 transfer, not W98 rearm deadline. W70 prior 19–26 us timer IRQ to motion callback measured at another firmware/version; cross-version difference cannot be used as direct preparation timing subtraction. W99 does establish ordinary SPI callback path has a >6us observed spread and the W98 tight A-to-B scheduling cannot be evaluated on nominal wire time alone. Need separate same-transaction software launch/gate/END correlation and ideally independent optical timing, not cosmetic zero faults.
No further flash/arm pending. W99 remains default-disabled after completion. Next: derive safer architecture with verified original event sequencing and passive independent observations; do not resume W98 or claim exposure lock.
