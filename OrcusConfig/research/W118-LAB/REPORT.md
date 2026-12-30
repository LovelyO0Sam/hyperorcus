# W118 ordinary private report initialization: isolated offline candidates

Original project Qiye-Theideamaker/ViperV4Pro-OpenConfig; noncommercial ORCUS research only. Two independent bases preserved, **no automatic flashing or release package**: currently used W112 family and unflashed W113 cancellation-correction family. W115, W116 or any later speculative changes are excluded.

## Scope and why these are independent of sensor timing

W28's older split-final-DMA eight-byte overlapping copy (rx+4 → rx+1) is specific to experimental multi-stage transfer, absent from the stock native W112/W113 six-byte motion burst. Porting it is not an equivalent normal-path optimization. The stock native callback 0x0E07EEE0 decodes status and observation into separate globals, then uses two halfword loads/stores for XY. Its raw DMA pointer is rx+1, normally odd aligned. The W28 aligned-word load optimization cannot simply be reused, and changing to an unaligned four-byte access or reading beyond the actual transfer would introduce assumptions. M1's old status-byte reuse could avoid one instruction but alone is too small for another release. W5's TX initialization remains excluded: W112 intentionally preserves CS-to-START margin, and prior W111 research rejected altering that setup.

Instead W112's previously proved native 16-byte private record clear can be ported verbatim to **two adjacent, still byte-loop-initialized record types** of exactly the same native report producer.

- Native 0x23002AC6, physical image offset address 0x0E08B3DE: button/status type-2 input path when the ordinary queue is empty. Byte zero is immediately overwritten with native type 3 at 0x23002AD2/AD4.
- Native 0x23002A58, image address 0x0E08B370: generic 8/12-byte chunk packing (native dispatch types 6–10). Both middle and final chunk paths overwrite byte zero before queue publication: 0x23002C46 (middle), 0x23002A82 (final). Original data copy starts at SP+2, source is distinct native producer-message data. Existing source length, data packing, type/length encoding, return/overflow behavior and queue policy unchanged.

Exactly 20 actual changed bytes per image. Replace the two original 12-byte local initialization blocks with literal W112 type-3 initialization bytes 002300930193029303939B42: MOVS zero, four aligned word stores [sp], [sp+4], [sp+8], [sp+12], CMP self (preserve former memset final NZCV). Both share the native 56-byte stack frame (36 saved registers bytes + 20 local bytes), 8-byte record alignment and 4 untouched local tail bytes. No external branch/pointer into replaced interiors, single direct producer callsite at 0x23002CEC. Only extra initial store is byte 0 of the private stack, overwritten before any record publication. No move of code, stacks, driver buffers or descriptors; no additional timing, resource, IRQ, sensor, RF or permission access.

## Offline evidence

For **each of W112 and W113**, 1475 producer comparisons across all native dispatch types, varied lengths/segmentation, rates, queue depth/full/near-full, wrap, capacity, masks, and original stack fill. 24 button-path and 2255 generic-chunk initializer executions per baseline. Every initializer 70→6 Thumb instructions and 15→4 local stores. Whole-path instruction reduction is exactly 64 times number of initializations, no effect if path is skipped. Native records and all bytes outside private stack, queue records/indices, source buffer, callee registers, SP, BASEPRI, PRIMASK and APSR matched. The four reserved private stack bytes remain untouched. No direct device IO.

Additional per base:
- 2304 normal type-3 producer scenarios retain identical full native traces, 8 other routes retain queue and report output, 32 normal USB submission failure/retry/disconnect/reconnect scenarios.
- 64 button-report USB failure, retry, disconnect/reconnect and successful native completion cases (allocator/hardware boundary mocked).
- 320 auxiliary native enqueue/peek/repeated peek/pop/full queue refusal cases across segment lengths/rates/wrap. 72 injected nested private stack cases, with distinct source and independent stack frames; demonstrates unchanged program output under these imposed interleavings, not physical reachability.
- SPI launch, completion IRQ and native motion decoder regions byte-for-byte same. 96 native motion/IRQ life sequences and 36 foreground/IRQ interleavings identical.
- 512 native stock motion-worker ordinary cases, real modeled purge status -35, 48 cancellation/reacquisition cases each. W112's existing cancellation behavior remains unchanged, W113's previously validated cancellation guard remains intact. W118 does not silently merge the two bases.

## Candidate identities and status

W118-FROM-W112-OFFLINE.hex SHA256 871ad66d3283691d74413aab5e569814ecaa5865fc3ada0c89b30f32176e6d19 (base 59caff9a5fdefc7620b4578dcc307af2d3485a1ed7728bb0442dfdce431e8d2e).
W118-FROM-W113-OFFLINE.hex SHA256 ec2985bee20419ef44c8866ccdfc45f55ec5b85cace863eec46b5ee93315a994 (base 78f588d4780a3f8f0378079b4fffb200c4db71834b3ef9c4b36761fb12b97137).
Both reparsed from Intel HEX; sparse address set, entry and expected differences exactly verified. Original bases and all earlier research/releases untouched.

User-visible latency gain will depend on actual use of button/status and auxiliary paths; 64 simulated native instructions is not a guaranteed measured microsecond gain. Normal type-3 motion input already optimized by W112, no further improvement to that path or actual exposure phase claimed. No SensorLock, optical confirmation, minimum physical latency or flash recommendation from this result alone. Existing GET schemas are unchanged on purpose (0x0112/0x0113 respectively); any separately authorized release must choose unique schema and preserve exact image/package rollback checks. No updater, receiver change or zip generated.

Reproduce: python -B audit.py; python -B lifecycle.py; python -B motion_regression.py. Low-priority serial native replay. Data: regression.json, lifecycle.json, motion-lifecycle.json.
