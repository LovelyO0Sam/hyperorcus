# W111 mouse-only: pre-CS acquire loads, offline candidate

## Scope and provenance
Derived from W108's stock-based builder, preserving the complete W108 read-only diagnostic protocol and the W108 startup recipe/allocations exactly. The W109/W110 offline proposals are not prerequisites or part of this candidate. No added IRQ, SPI mode, clocks, capture, sensor register command, MMIO address, exposure actuator, receiver or host changes. The parent, protected images, other research and releases were not edited. This directory is a laboratory candidate, **not a hardware-validated release**.

## The complete image difference (8 bytes)
| W108 call site | Was (little-endian instruction bytes) | Now | Meaning |
|---|---|---|---|
|0x0e06dc3e|12f013fc|d0e8af0f|native acquire-load of first original readiness word|
|0x0e06dc5c|12f004fc|d0e8af0f|native acquire-load of second original readiness word|

Both old BL targets contain exactly LDA r0,[r0]; BX LR. Both new instructions are byte-for-byte copied from that helper; they are not relaxed loads. No state cached, no retry removed, no locks weakened. Firmware entry, layouts, all remaining bytes and recipe/diagnostic schemas match W108. The new path does not update the scratch LR at these two points. The native prologue already saved incoming LR on the stack; all exits return through POP PC, and the next BL establishes its own LR before asserting CS. No external direct branch/literal pointer to either replaced instruction's second halfword was found. This is an architectural/known-image audit, not an exhaustive proof of all possible indirect dynamic entrypoints.

## Offline evidence
Read native-regression.json and diagnostic-regression.json for complete counts. Selected results:
- 320 differential request executions across lengths, gate states, busy flags, command bytes, aligned/unaligned pointers and interrupt masks; 35 accepted starts. Identical acquire addresses/values, MMIO reads, memory writes (including size/order), registers r0-r12, SP, APSR, BASEPRI and PRIMASK. Both bytes-on-wire preparation and all successful CS/START markers matched.
- Normal CMD 0x16, n=6: whole dispatch-to-return 112 -> 108 retired/emulated Thumb instructions; entry-to-CS-low 40 -> 36, entry-to-START 107 -> 103. Explicit native trace from CS-low onward identical; CS-low to START 67 instructions in both. Exact counts are for this emulator fixture, not physical cycles, SCLK edges or measured latency.
- 96 accepted motion/IRQ lifecycles and 36 interleavings matched. The W108 stock-based image dispatched thread callbacks in all these stimuli, unlike the unrelated W5 direct-dispatch policy. Spurious END and second launch did not duplicate callbacks.
- 96 stock recipe traces and 6 callee ABI cases; 47 calibration, 7 CS transaction, 112 recovery cases. Diagnostic GET valid/invalid/revocation/guard/window regressions passed. No additional diagnostic MMIO writes. Same magic, schema, packet bytes as W108; **existing GET response does not attest W111 vs W108**.
- Emulator caveat: Unicorn global data-read instrumentation disturbed some Thumb IT execution in exploratory tests. The committed replay uses code hooks at the actual LDA for readiness operands, bounded peripheral-read hooks for MMIO reads, broad write tracing, and flushes translated blocks between stimuli. It does not claim to have instrumented all RAM reads.
- Offline HEX serialized then independently parsed: identical sparse map, entry, and expected 8 changed bytes verified. SHA256 8b2098aa69464764f04b79c097f64b40a5d8231cfbc7177dcebbb63e1d27e155.

## Deployment and interpretation
Suitable for consideration as a **mouse-only** release after the parent integration checks: independently verify packaged source/HEX and supported updater identity/path, retain tested W108 rollback, verify positive completion and readback if the supported updater can provide it. No automatic enrollment/flashing from this research folder. W108/R baseline pairing and panel protocol are unchanged. If positive readback is unavailable, report that limitation; a matching W108-compatible diagnostic GET is not a unique image identity.

The optimization removes branch overhead **before** CS. The on-device minimum time from the preceding transaction or external event to CS, instruction fetch stalls, preemption, optical exposure phase, sensor response and click-to-photon are not measured. Avoid translating the four retired instructions to a guaranteed number of microseconds. A separate 6-byte TX-fill candidate was rejected because it would decrease CS-to-START setup margin; its code is not in this image. No frozen-frame changes, flash authorization changes, physical SensorLock or FrameSync breakthrough is claimed.

## Reproduce here
Run python -B native_check.py, then python -B verify111.py. Only local test artifacts are created. No real device is opened. Do not treat the hex as an updater executable.
