# Ordinary button timing functions

> Scoped comparison spans, not full decompilation. N+ = original virtual native function/call boundary, S = source-only. No device or peripheral execution.

| Ordinary entry | Address | Span | Grade | Interpretation |
|---|---:|---:|---|---|
| button_edge_state | 0x23001e20 | 416 | N+ | normal raw logical transition, accepted state, debounce/rapid, post-accept pending |
| button_continuation_state | 0x23001fe0 | 388 | N+ | confirmation using caller observation; pending lock cleared, mapped event or rearm result |
| button_continuation_schedule | 0x23001c60 | 382 | N+ | six normal timeout routes; two other callbacks delegated, not evaluated |
| ordinary_delay_cache_copy | 0xe06c108 | 38 | N+ | six profile bytes copied; first four used here |
| ordinary_pre_press_delay_get | 0xe06c138 | 6 | N+ | cache +1, normal press pre-confirm delay, prior getter unindexed |
| ordinary_pre_release_delay_get | 0xe06c150 | 6 | N+ | cache +2, normal release pre-confirm delay |
| ordinary_post_press_delay_get | 0xe06c15c | 6 | N+ | cache +3, post-accept pending period |
| ordinary_post_release_delay_get | 0xe06c168 | 6 | N+ | cache +4, post-accept pending period |
| ordinary_work_timeout_submit | 0xe07db68 | 86 | S | zero immediate work-submission branch; positive delay inserts timeout |
| ordinary_kernel_timeout_insert_prefix | 0xe07e670 | 118 | S | positive timeout argument with elapsed and extra tick arithmetic; no clock read executed |
| ordinary_button_state_atomic_get | 0xe0802e6 | 6 | N+ | ordinary notification scalar read; preserves logical event argument |
| ordinary_button_state_atomic_set | 0xe080306 | 14 | N+ | ordinary notification scalar update; no peripheral action |
