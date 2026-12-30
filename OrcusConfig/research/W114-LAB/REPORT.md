# W114 native motion lifecycle / epoch-fence audit (no firmware)
Pinned installed-family baseline W113 release (HEX SHA256 78f588d4780a3f8f0378079b4fffb200c4db71834b3ef9c4b36761fb12b97137), W112 predecessor only for ephemeral W59-like comparison. No file or device changes to either release; no flash, firmware candidate, RF/IRQ policy or permission changes.

## Real scheduler context evidence
Native instruction/data scan identified exactly two direct callers of the stock sensor reconfigure selector 0x0E072A20: 0x0E06D448 and 0x0E06E8D2. It selects fixed packed vtable 0x0E08A50E, slot +0x4B is Thumb 0x0E07F7E9, with original config 0x0E089FA7. The native initial sensor setup selector 0x0E0728C4 has corresponding callers 0x0E06D3E0/0x0E06E8B6.
- Runtime reset caller resides in native thread entry 0x0E06D298, created through 0x0E06D23C. The native TCB initialization replay actually wrote priority **10** to TCB 0x2300A5B0+0x0E.
- Motion worker 0x0E07EF64 created by 0x0E07F244/25E writes priority **6** to TCB 0x2300B808+0x0E.
- Boot main 0x0E07D0B4 (calls 0x0E06E840) is initialized at priority **0**, TCB 0x2300B618.
- The actual native scheduler ready insertion ordering compares signed TCB+0x0E priorities at 0x0E07DD34..42, smaller number ordered earlier.

This gives a useful normal-runtime invariant: an uninterrupted priority-6 thread between successful get and callback cannot ordinarily be preempted by a ready priority-10 thread. Our previous arbitrary reset interleave is NOT proof of a real observed or universally reachable runtime preemption. The affinity/core is unchanged. The native producer instead runs under the original SPI completion interrupt and can preempt the worker.

Not yet a global lifecycle proof:
- Boot main creates the runtime reset worker before sensor probe (0x0E06E876 -> 0x0E06D4DC -> 0x0E06D23C). Native creation immediately suspends it, but the native wake/work handler 0x0E06D538 can resume it through 0x0E06D60C -> 0x0E06D4A8. Absolute reachability ordering across boot waits, peripheral wake and reinitialization is not proven.
- Kernel code supports dynamic priority changes and mutex priority inheritance (0x0E07DFB4; e.g. priority-inheritance code at 0x0E07D5D6/61E/67E). No proof that every relevant path maintains priority 6/10 through every callback and wake/reset interleave.
- Native reconfigure updates callback/config under its existing BASEPRI critical section, restores BASEPRI at 0x0E07F83E, executes ordinary original state resets, and only later purges motion queue at 0x0E07F876. It is not one atomic config+purge event. Do not increase interrupt masking to manufacture atomicity.
- Boot priority0 path may be serialized by actual startup conditions; these conditions require complete proof, not assumption. No claim this path has reproduced the physical bug.

## No existing persistent epoch found (real reset replay)
The original native selector 0x0E072A20 with stock config object was executed to completion in emulation, including native pointer assignment, state stores, atomic clears and k_msgq purge. Only original watchdog and synchronous sensor I/O are stubbed (no actual commands sent). It was applied after a successful native dequeue, with the queue empty and no waiter. Repeating reset 1, 2, 8 and 256 times gives identical bytes for the 40-byte motion queue, 32-byte backing area, six-byte sample, callback/configuration, sensor-ready/status/mode and native atomic markers being considered as potential fences. The stock queue pointers also reuse their values after eight identical enqueue/dequeue cycles. None of these fields distinguishes a past reset from no reset. Native purge writes cancellation to a blocked waiter, but a successful dequeued worker is no longer in the linked wait list. W113 correctly handles the blocked cancellation only.

A monotonic generation is not present in the known stock state. Do not use READY, callback pointer equality, queue count or pointer comparison as an epoch token; each can exhibit ABA. This is a failure to prove an invariant, not a claim about all bytes of SRAM or every conceivable alternate status register.

## Bounded native SPI-END interleave evidence
An eight-by-six complete-sample comparison was kept only in emulator memory, using the same known prior 48B area inside the stock radio ring2 reservation. Normal backlog 64 cases: stock misses 224 and duplicates 224; hypothetical snapshots preserve all. Native ring init selectors 0..6, six legal stock length-coded ring2 scenarios and four-byte raw ring wrap did not touch the known boundary. Prior W81/W86 uses that 124B state area, but this is not proof of all lifecycle aliases.

Five forced scheduling sequences saved the worker CPU context after successful dequeue and executed native SPI launch and END on an independent emulated stack. These are explicit *modeled* preemptions, not evidence of actual scheduler reachability. Original get → actual native reconfigure one, two or eight times → new native sample B → resume:
- W113: B, B (stock global-sample semantics).
- Hypothetical private record: A, B (A was already taken from the old lifecycle).
A separate modeled different callback accepted by native reconfigure (mock configuration object, not a known stock alternative or device mutation) shows A delivered to that **new callback** too. A separate nine-SPI-completion overflow before worker resume retains only latest pending B while A is already in flight; this is stock overflow, not evidence of sensor configuration reset. Boundary canaries matched, native busy/END/semaphore restoration asserted for every nested SPI completion. No hardware, IRQ priority measurement or actual optical capture.

## Decision
Do not ship or build a W114 snapshot firmware. W113 standalone cancellation has independent evidence. A correct complete-snapshot path needs either:
1. An end-to-end scheduling/ownership proof covering boot, dynamic priorities, blocking callback paths, actual reconfigure, producer IRQ/overflow and queue initialization; or
2. An independently authorized and proven existing lifecycle generation/serialization mechanism. No such mechanism has been identified in stock. Do not allocate an invented generation or use undocumented resources.

Files lifecycle_audit.py, lifecycle-audit.json, interleave_audit.py, interleave-audit.json are complete reproducible offline evidence; the hypothetical image exists only in emulator process memory. SensorLock, physical latency or frequency of real cancellations remain unverified.
