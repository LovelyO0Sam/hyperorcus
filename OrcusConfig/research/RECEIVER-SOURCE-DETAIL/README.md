# RECEIVER-SOURCE-DETAIL — ordinary accepted source lifecycle

Scope: Crystal 8K stock CPURAD 0.0.1.9, clear locally available original file, pinned SHA256 `3c78ed550e27544dda29ad9ac573768f2088fd6fc899fa7114a72496266bf4d3`. Only the already accepted ordinary decoded mouse report consumer and general-purpose software FIFO/allocator interfaces. No device access, MMIO, firmware writes/output or upstream polling. Excludes upstream receive/parser/mixed message types, pairing, authentication, encryption, identity, signing/protection, permissions and hardware resources. Exact R38 final clear image correspondence remains unknown (RECEIVER-VERSION-CHECK). This is a supplemental functional map, not a full firmware decompilation.

## Newly verified normal source ownership

The ordinary worker at 0x230019BC now has an identified source FIFO object (0x230058A4, loaded from its existing literal at 0x23001B8C), rather than only a mocked get call. Ordinary get veneer 0x23003960 reaches native generic FIFO get 0x0E0BB67C. The worker's ordinary type-2 source record has native link/header and decoded report payload; the preceding producer is not mapped. Native generic append/get with a correctly formed ordinary local record was exercised, not a reconstruction of upstream receive behavior.

Four new bounded native virtual groups (`source_detail_native.py`, `native-evidence.json`):

1. Direct source ownership: use native generic allocation shim 0x0E0C27BA (generic fixture pool callback; 14-byte ordinary source record allocation requests 18 bytes including its allocator provenance word), native FIFO initialize and append two ordinary reports. Actual source worker consumes them in FIFO order by the actual get rather than a mocked data pointer. Actual release shim 0x0E0C27EA passes the saved allocator and allocation base to the lower generic release boundary. That boundary is stubbed and immediately overwrites only the released fixture payload to model storage reuse. Actual ordinary reports preserve all eight input bytes including signed wheel/XY and a button release across both frees; both source objects released once, source FIFO empty, ring completion offers reports A,B in order. This demonstrates independent ordinary downstream copy/ownership after successful admission, not proof of the original producer allocation callsite or real heap reuse/concurrency.
2. Generic wrapper ownership: native generic internal put with its allocation-wrapper mode calls an 8-byte wrapper allocation boundary, links the ordinary payload pointer, and native get frees only the wrapper while returning the original payload. A separate native release call then releases the payload's allocation. These calls are an isolated generic interface control, not proof the app source uses wrapped nodes. Retaining a wrapper instead of the returned payload would be the wrong ownership lifetime.
3. Actual empty-source get: no-wait returns null. All-ones worker timeout follows the native path to the scheduler-wait boundary with the FIFO wait list and two all-ones timeout words. Stops there; no thread scheduling or timer is simulated. Static generic put has a branch for an already waiting consumer that directly hands over the payload pointer and schedules via existing kernel boundary, instead of inserting a list node. No actual producer/scheduler call chain verified.
4. Actual ordinary notifier: gate0 posts nothing; gate1/latch0 posts once, sets the latch; two more calls while latched post nothing. The post interface 0x0E0BBAF8 is explicitly stubbed, accepts different software objects to the source FIFO, and is reached through 0x0E0B26F4. This proves coalescence and the distinct interface, **not** source worker wake or latch-reset timing. Do not assume calling this helper retries a failed ordinary ring submit independently.

## Source-level map (normal software only)

Pseudocode is a high-level semantic reconstruction. Generic APIs' exact public symbol names, original queue publisher, scheduler internals, allocator capacity and producer memory provenance are not established.

    generic_allocate_with_provenance(pool, size, allocator_callback):
        base = allocator_callback(pool, size + header, ordinary_alignment)
        if success:
            save allocator provenance; return payload
        else return null

    generic_fifo_init(queue):
        head = tail = none
        wait_list = empty

    generic_fifo_append(queue, source_payload):
        enter ordinary software critical section
        if waiting_consumer: transfer pointer to wait result
            # scheduler/waiter internals not executed
        else: link directly behind existing tail
        exit ordinary critical section

    generic_fifo_get(queue, timeout):
        enter ordinary software critical section
        if head:
            unlink one head; update tail if last
            if allocated wrapper: return payload after releasing wrapper
            else: return direct payload
        else if no_wait: return none
        else: call existing scheduler wait boundary
        exit ordinary critical section via appropriate boundary

    ordinary_source_worker:
        message = generic_fifo_get(source_fifo, indefinite)
        if decoded ordinary report:
            transfer a copy to ordinary destination queue
            release message via its saved allocation provenance
        # service ordinary endpoint and later loop
        # previously verified full-queue branch loses source on admission refusal

    normal_notice:
        if existing gate and atomically acquire existing latch:
            post ordinary coalesced notification
        # no verified connection to wake source_fifo's indefinite wait

Evidence codes: N = actual native instruction path with explicit virtual fixtures/stub endpoints; S = static known normal software interface, unexecuted branch; B = opaque boundary stub, no proof of internal behavior. Catalog does not assign percentages of complete firmware.

## Consequences for reliable ordinary admission / rate-transition fixes

- Native FIFO get and release both exist. The successfully popped source payload belongs to the consumer until released; native release uses stored provenance. Native successful downstream copy remains valid independently of the source storage. This is supportive evidence for the earlier ownership contract's "only release source after successful handoff" concept.
- This **does not** establish safe capacity/backpressure, an independent producer wake on ready transition, acceptable retention duration, legal source FIFO republishing, or cancellation/reconnect identity. The generic append interface is validated in an ordinary fixture, not as a proven app source-producer entrypoint. Normal direct handoff to waiter makes republishing an old source from a separate context unsuitable as a general fix without a verified contract. Avoid re-enqueue/dummy messages and generic scheduler calls in the stock build based solely on this map. No firmware patch is proposed.
- Existing ring admission refusal bug from ORDINARY-REPORT-LAB and cross-rate ordering from RECEIVER-RATE-MAP are not rerun. New tests use small, successful normal source FIFO traffic and one explicit isolated generic wrapper control.
- Need owner identity, exact normal producer/consumer signaling and definitive completion/cancel semantics from legitimate ordinary source or supported APIs before a reliable retry/wake implementation. If app source creator is mixed or unknown, stop at this boundary. No physical latency change has been measured.

## Reproduce

From this folder with the existing local Python/Unicorn dependency:

    python -B source_detail_native.py
    python -B verify_evidence.py

Four bounded native groups, no saved modifications to stock or other research. Native evidence records stub boundaries and hardware_tested/physical_tested=false. The verifier compares regenerated JSON, pins the source file SHA through the native script, and verifies the supplemental map and hashes.
