# W210C staged publish candidates (internal offline only)

The previous W210C/R41 host measurement is in research/DOT-W210C-LINK-EVIDENCE: wireless 6605.6 Hz and wired 7663.1 Hz, P99 arrivals 444.4/351.4 us. For timing evidence, not physical end-to-end latency.

First candidate DOT-W210C-EARLY-PUBLISH-LAB splits raw hardware END latch read from service pairing: disarm and read the raw latch first; then publish the next phase; only then perform the same service capture, restore compare, and run existing correction. Same injected time stamps pass the same guards; late pairing remains rejected by existing maximum age. 144 differential virtual scenarios: 11 fewer instructions before phase-1 publish, +3 total. All existing test210, compare, loop, extra, diag pass.

Second candidate DOT-W210C-EARLY-PUBLISH-FAST0-LAB additionally specializes the known phase-0 wrap event branch without changing peripheral access order, stage counts, state, or guard behavior. 48 wrap cases exact state/peripheral traces; 144 differential publish cases: -15 instructions before publish, -1 total in tested phase-0 path; other phases incur +1 instruction in wrap helper. Full existing tests pass. Raw candidate W210.hex is generated internally, NOT a release. R41 unchanged. No changes to timer compare settings, SPI configuration, interrupt priorities, grants, bootloader, or restoration contract. No device access or flash.

The new service capture occurs later, so potentially rejects previously valid phase samples; service-age-sensitivity.json describes hypothetical extra ticks applied to old observed samples, not a prediction. The new sequence must be checked on hardware with common-clock phase timestamp and actual USB data; do not claim stability, 8 kHz or physical exposure lock. Existing R41, W210C and rollback packages unchanged; no new updater EXE. COPY8 earlier candidate is not combined: largest contiguous remaining pool 46 bytes, insufficient for the independently proven 56-byte helper. Do not bypass allocation checks.

Reproduce using configured Python 3.13, firmware.py then test210.py, test_compare.py, test_loop.py, test_extra.py, test_diag.py, test_early_publish.py, test_fast0_wrap.py. Physical validation not completed.

