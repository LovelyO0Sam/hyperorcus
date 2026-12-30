# Motion backlog ownership audit (not a new release)
Input: versioned W112. W113 standalone fixes only failed/canceled native get. This independent audit does not modify W113 or generate a backlog firmware file. The W59-like comparison exists only in emulator memory.

## Verified stock layout and normal backlog
The original motion queue 0x2300DE70 has eight 4-byte notification records in 32 bytes. The producer updates the native six-byte global sample (two one-byte flags and signed 16-bit X/Y). It posts 0xFF; the worker consumes notifications then reads the global sample pointer. With a delayed worker, distinct earlier samples are replaced by the latest before callback. Native replay of 64 sequences (wired/wireless, four rates, backlog depths 1..8) demonstrates 224 missing earlier samples and 224 duplicate latest-sample callbacks. The ninth-notification purge remains stock.

A W59-like 8x6 complete-sample buffer fits a known prior state area: 0x2300EDFC..0x2300EE2B, inside radio ring2 reserved stride 298B, immediately beyond its original 8x12B entry region. The old W81/W86 diagnostic builders use a 124-byte state block starting here; actual prior experiments used the matching versions. W112 itself has no direct pointer into this 48B region. Six stock radio queue base references and 16 direct helper-call sites were identified; original selector-2 capacity is fixed at eight. Emulated radio initializers for all seven selectors, six legal length-coded ring2 cases and raw four-byte ring push/pop leave the candidate 48B intact. No physical address alias or dynamic caller reachability beyond these stock paths is claimed proven. The in-memory comparison preserved all 64 sequences with 0 missing or duplicated callbacks and the original ninth-record purge threshold.

The stock producer has one known registered entry pointer and reads the SPI-owned buffer before native busy clears. Native callback config object contains the expected callback pointer; the actual function reads flags and X/Y synchronously. However, the callback global is configured dynamically by the original initialization and reconfiguration routines. Those routines accept a pointer, and the worker reads the callback global just before dispatch.

## Blocking lifecycle invariant
A successful native dequeue does not imply that the sensor configuration epoch remains unchanged until callback. In an offline emulator interleaving, worker dequeues A, the native purge executes, producer publishes B, and only then the interrupted worker resumes.
- W112 old global sample behavior: B, B.
- The W59-like private snapshot behavior: A, B.

The latter accurately preserves ordinary queued deltas in steady state but may dispatch pre-reset A into a new reconfiguration epoch. Neither image invalidates already-dequeued A on a purge boundary. Without a proven generation fence covering all relevant lifecycle paths and owned by the same queue synchronization, the correct replacement semantics across reset are not established. A simple additional pointer/queue-empty check is insufficient because A can be held in the worker's local stack while B has already entered a new cycle. This is a real blocker, not justification for deploying borrowed state or guessing timing.

Recommended future work: define the legacy epoch/reset contract, prove all reset/config update entry paths in the pinned image, and establish an atomic generation check without introducing hidden RAM or changing RF format. Until then retain W113's standalone cancellation fix; no full-buffer candidate is generated. Physical backlog frequency and SensorLock remain unverified.

Reproduce using python -B backlog_audit.py, which creates only backlog-audit.json.
