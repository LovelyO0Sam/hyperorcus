# W146: ordinary input ownership across shutdown/resume and profile selection

Scope: read-only offline emulation of the pinned W134 and comparison with the previously pinned stock/W131 native ordinary paths. This is not a firmware release. No hardware, HID, flashing, unknown sensor experiment, security settings, or physical MMIO access. All input payloads, clocks/peripheral state and transport modes are fixtures.

## Prior coverage and new scope

W134 already exercises 576 FIFO cases, 64 blocked-get wake cases, 192 delayed SPI cases, six forced nested lifecycle cases, 96 previously accepted SPI lifecycles and 36 foreground/IRQ cases. W135 checks valid ordinary profile storage/readback and schedule counts, but stubs profile application and excludes profile reset. W114 proves the runtime reset worker priority; W145 proves the normal mode-4 launch descriptor excludes the forced direct-report fallback of W138/W139. W146 therefore does not repeat those old forced interleavings as evidence of actual bugs.

## 1. Owner/priority and shutdown ordering

The original shutdown workqueue initialization, callback registration, ordinary shutdown prefix, final cleanup, resume worker, ordinary control worker, profile-selection command and normal motion-profile selection are byte-identical to stock. The already optimized low-level SPI launch is byte-identical to W131. Actual native TCB creation (stop immediately after priority/lock fields are initialized) gives:

| Ordinary owner | Priority (smaller = higher) | Initial scheduler lock |
| --- | ---: | ---: |
| Wheel/button worker | 2 | 0 |
| Shutdown workqueue | 5 | 0 |
| Motion worker | 6 | 0 |
| Resume worker | 10 | 0 |
| Ordinary profile/control worker | 10 | 0 |

This sharpens W114/W145: orderly shutdown *can* preempt ready unlocked motion work. A ready unlocked motion worker runs before ordinary runtime resume/control, subject to actual scheduler state; no live scheduling or context switch was measured.

24 native lifecycle cases cross two transport fixtures, two original shutdown branches, modeled STOP event vs no STOP event, and three ordinary input states (idle; active but not completed acquisition; completed record queued before the motion worker runs). Run the actual original shutdown through final SPI cleanup, stopping before unrelated platform power code; external hardware/interrupt services are stubs. Result:

- When an acquisition is active, the first native stop helper alone leaves the software busy marker set in both STOP fixtures, but final teardown clears it, disables the ordinary ready state and clears the descriptor.
- A synthetic old completion after final teardown results in **no new queued sample** in all 24 cases, not a null-descriptor callback. This is a negative control; real delivery of that interrupt after ordinary shutdown is not established.
- An already-queued completed record is not discarded by shutdown (8/8 relevant fixture cases). With the priority order above, the existing motion worker can consume it before lower-priority resume. W146 executes that order, observing the original complete payload once at the existing callback boundary. It does not emulate final report delivery after disconnect or claim that the stock behavior violates user expectations.
- The actual original mode-4 reapply path, with modeled lower sensor services, retains W134's queue/token cleanup. All 24 cases subsequently deliver the first new complete record exactly once through the existing callback boundary. No physical wake latency or SPI timing was measured. A real completion late enough to occur after a *new* transfer has already started is not modeled as a normal event, and cannot be ruled out solely by this evidence.

## 2. Legal profile transition and capture-versus-consumption ordering

18 native cases (two transport fixtures, profiles 1/2/3 including selection of the current profile, three acquisition orderings). The native ordinary profile selection and readback execute with stock mode-4 descriptor and normal SPI producer. For changed selection, native software changes the selected-profile index *before* submitting deferred profile apply to the scheduler; persistence and physical configuration are not performed. The actual native motion callback is traced through its current-profile selection, then stopped before additional transform and transport processing.

- Completion and motion consumption before selection change: old index (six controls).
- Old acquisition started before selection, completes after selection and deferred-apply submission: new index (four actual profile-change fixtures and two same-profile controls); original signed input bytes are unchanged.
- Acquisition after selection: selected new/current index (six controls); no claim that the physical sensor configuration has already applied.

The middle condition does not require an invalid descriptor or scheduling a lower-priority control worker over an already-ready motion worker: the old transfer can be asynchronous while motion is waiting; control can change selection before the completion wakes motion. This is a genuine ordinary software ordering possibility, not a measurement of its frequency. It does **not** prove that the final report is wrongly transformed or that capture-time rather than delivery-time profile association is the manufacturer's intended behavior. No difference in physical DPI, angle correction or latency is established. Both the original stock transition and callback profile-selection instructions are unchanged in W134.

## 3. Safe recommendation

Do not discard old motion/scroll records or add blanket resets simply to force a lifecycle invariant. That could lose legitimate input. If ordinary usage later produces reproducible wrongly scaled/rotated motion across a profile change or stale motion across reconnect, collect a calibrated ordinary input trace that identifies capture, profile request/actual application, host reception, and intended policy. A possible future correction would associate each ordinary completed record with its actually applied configuration generation (rather than only the requested active profile), and transfer ownership exactly once only at an explicitly verified ordinary transition boundary. No extra state allocation, interrupt masking, register modification, or firmware candidate is justified now.

## Reproduce

From this directory, python -B check146.py. Runs single process at below-normal priority via the existing W113 emulation import. 5 native creation paths, 24 shutdown/resume cases, 18 native profile-boundary cases, source pin checks. evidence.json is one successful JSON result. The script writes no files. The old images and prior research files were not modified.

Known gaps: actual current scheduler state and interrupt delivery, hardware STOP timing, completion after a fresh transfer begins, a blocked in-flight callback spanning resume, actual profile application/transform timing, transport acceptance or host-visible incidence. Genuine SensorLock/FrameSync and physical latency remain unproven by this ordinary input audit.
