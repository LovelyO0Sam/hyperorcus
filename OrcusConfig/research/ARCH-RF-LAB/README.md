# ORCUS ZERO / Crystal 8K: ordinary wireless input to USB audit

Scope: downstream of an already accepted normal input report, not RF security, firmware writing or hardware access. This is not full decompilation or SensorLock. No device I/O. Historical measurements are not repeated here.

## Version and evidence

- Wired mouse: research/W134-LAB/HARDWARE-RESULT.md records installation of W134, with the receiver explicitly untouched. W134 is not a receiver build.
- Latest receiver release found: release/W88-R38-DIAGNOSTIC/manifest.json, CPURAD SHA256 690af5fe7b4812fe3aa968928e4fabe2682634888c2d5b73ae7699927cbc5f01, hardware_tested=false at packaging time. No statement about the currently plugged-in receiver version. R39 is an offline analysis tool, not release firmware.
- Receiver stock 0.0.1.9 CPURAD HEX SHA256 3c78ed550e27544dda29ad9ac573768f2088fd6fc899fa7114a72496266bf4d3. Stock ordinary path: USB producer 0x230018bc; 16-byte internal queue entry, motion ring 2, peek 0x23001c50; worker at 0x23001a0c stages eight host bytes; 0x23001e9c submits to the endpoint; completion at 0x23001838 retires an in-flight queue head before considering its successor. These addresses refer only to this stock receiver and known ordinary data paths.
- receiver_stock_replay.py executes only the ordinary stock worker tail and its completion callback with a successful endpoint stub. One preexisting report, 3 synthetic interleavings: normal/no preemption = 1 submission; completion before worker checks head = 1; completion between peek and busy check = 2. Current receiver source already fixed that issue in R27 by checking busy first. research/W34-R27/usb_head_guard.py covers 225 interleavings and later research/W88-R38-LEASE-LAB/usb38.py reuses those checks. Do not re-patch the old bug; neither this replay nor those tests establish physical interrupt occurrence.
- R31 historical CSV research/W81-R31-FAST-DIAG-LAB/wireless-batch.csv is 18 batches of 63 (1,134 counted observations); each row stores only its FINAL phase, with 6 rows per mode. USB motion completion last values 24,21,21,15,18,23 us, not a per-report latency distribution. R30 LIVE-RESULTS.md explicitly uses independent modes referenced to software SOF. Neither establishes paired submit-to-host latency, percentiles or exposure phase.

## New functional finding and independently testable guard

R39-AUTOTIN-OFFLINE-LAB/autotin.py:54 checks ACK time against actual-token-time + nominal 125us, not the next actual IN. With the next IN one microsecond early an intentionally inconsistent decoded ACK after that next IN can still be credited to the prior transaction. This falsely certifies a software timing trace, not a defect proven in a physical receiver or a measurement of latency improvement.

token_gate.py wraps the original parser without altering it and rejects ACKs associated with a superseded motion IN, including timestamp ties at the boundary. It consumes the same iterator once; this conservative addition cannot upgrade software-SOF or completion traces to actual host-token or exposure evidence. Existing baseline flags are preserved. test_token_gate.py constructs both clean and mislabeled 24,000-report traces and smaller edge cases. Run locally from this directory with python -B test_token_gate.py. No device, write, download, build or flash is required to run the tests.

Next useful low-latency work: apply the guard to future *actual decoded host-token* data before selecting any smaller T_IN margin; separately correlate each accepted movement report with host consumption and examine late/missed polls rather than subtracting independent last-phase readings. No physical transfer delays, end-to-end latency, or exposure measurements are supplied by this audit.
