# Ordinary button recovery index

> Scoped original/W134 equality; N/N+ = native ordinary fixture or callback boundary, S = static, B = unexecuted external operation boundary.

| Ordinary entry | Address | Span | Grade | Meaning |
|---|---:|---:|---|---|
| ordinary_button_work_init_0 | 0xe069ca4 | 16 | N | initialize existing ordinary work object with original callback |
| ordinary_button_alternate_wrapper_0 | 0xe06a104 | 20 | B | other original rearm operations not executed |
| ordinary_button_work_init_1 | 0xe069cb4 | 16 | N | initialize existing ordinary work object with original callback |
| ordinary_button_alternate_wrapper_1 | 0xe06a224 | 20 | B | other original rearm operations not executed |
| ordinary_button_work_init_2 | 0xe069cc4 | 16 | N | initialize existing ordinary work object with original callback |
| ordinary_button_continuation_wrapper_2 | 0xe06a358 | 64 | N+ | cached logical observation and compensation |
| ordinary_button_work_init_3 | 0xe069cd4 | 16 | N | initialize existing ordinary work object with original callback |
| ordinary_button_continuation_wrapper_3 | 0xe06a3a8 | 64 | N+ | cached logical observation and compensation |
| ordinary_button_work_init_4 | 0xe069ce4 | 16 | N | initialize existing ordinary work object with original callback |
| ordinary_button_continuation_wrapper_4 | 0xe06a3f8 | 76 | N+ | ordinary read boundary, compensation and second-read guard |
| ordinary_button_work_init_5 | 0xe069d78 | 16 | N | initialize existing ordinary work object with original callback |
| ordinary_button_continuation_wrapper_5 | 0xe06a450 | 76 | N+ | ordinary read boundary, compensation and second-read guard |
| ordinary_button_work_init_6 | 0xe069d88 | 16 | N | initialize existing ordinary work object with original callback |
| ordinary_button_continuation_wrapper_6 | 0xe06a4a8 | 76 | N+ | ordinary read boundary, compensation and second-read guard |
| ordinary_button_work_init_7 | 0xe069e88 | 16 | N | initialize existing ordinary work object with original callback |
| ordinary_button_continuation_wrapper_7 | 0xe06a500 | 76 | N+ | ordinary read boundary, compensation and second-read guard |
| ordinary_button_workqueue_setup | 0xe06ab28 | 70 | S | normal workqueue setup calls all eight original work initializers |
| ordinary_work_init | 0xe08599e | 24 | N+ | clear original software work object, store callback and initial flags |
| ordinary_button_stop_cleanup_prefix | 0xe06abe8 | 80 | N+ | cancel eight ordinary work items then clear six normal records |
| ordinary_work_cancel | 0xe0859ba | 38 | N+ | ordinary timeout cancellation then pending work cancellation; no synchronous join shown |
| ordinary_timeout_cancel_prefix | 0xe085830 | 30 | S | clear native timeout-pending marker and request unlink if set |
| ordinary_timeout_unlink_no_link_boundary | 0xe085c28 | 22 | N+ | ordinary timeout cancellation no-link branch exercised; linked timer not executed |
| ordinary_queued_work_cancel_prefix | 0xe08585c | 78 | S | existing queued/running state consulted; cancellation status returned, no join proved |
| ordinary_shutdown_button_cleanup_call | 0xe06d5dc | 4 | S | normal shutdown directly calls ordinary button cleanup |
| ordinary_button_start_init_prefix | 0xe06ad60 | 54 | S | eight startup latch/pending bytes initialized; not proof of resume invocation |
