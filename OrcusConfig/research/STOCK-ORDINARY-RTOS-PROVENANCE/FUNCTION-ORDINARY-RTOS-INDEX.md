# Ordinary RTOS Semantic Provenance Index

Public source correspondence is semantic, not a recovered symbol. S=strong scoped code/source and prior ordinary evidence; C=compatible, exact implementation/config unknown; A=pure arithmetic. No full proprietary function reconstruction, no unknown call chains.

| Original ordinary address | Candidate public API semantics | Grade | Main evidence / direct caller |
|---|---|---|---|
| e0855fc | k_msgq_init | S | fixed record fields, original motion init e07f20e |
| e07d3e0 | z_impl_k_msgq_put | S | fixed-size copy, waiting consumer, wrap, no-wait error; existing veneer e087d84 |
| e07d494 | z_impl_k_msgq_get | S | fixed-size dequeue, waiting producer, no-wait error, wheel and USB driver ordinary callers |
| e08561a | z_impl_k_msgq_purge | S | empty count, read→write pointer, waiter end; original producer veneer e087d66 |
| e0857d0 | k_queue_append | S | non-wrapper-allocation pointer append; ordinary source publisher e06e018 |
| e07d6ec | z_impl_k_queue_get | S | remove pointer node; ordinary USB consumer confirmed RAM veneer |
| e0857fa | z_impl_k_queue_peek_head | S | node peek, no removal; earlier W151 observed helper |
| e07d55c | z_impl_k_mutex_lock | S | owner/count/recursive and no-wait error; ordinary USB callback e08304c |
| e07d64c | z_impl_k_mutex_unlock | S | recursion count, owner release; ordinary USB callback e083168 |
| e07d750 | z_impl_k_sem_give | S | no-waiter saturating count plus wake path; normal SPI completion e06d7fe |
| e08599e | k_work_init_delayable | S | zerofill/handler/flag, known idle and button work initialization |
| e07db68 | k_work_reschedule_for_queue | S | unschedule old delayed timeout + new ordinary request; normal rate/save/idle request callers |
| e085830 | unschedule_locked (semantic helper) | S | clear delayed bit, attempt timeout abort; reschedule/cancel callers |
| e0859ba | k_work_cancel_delayable | S | unschedule and async cancel; known idle cancel behavior |
| e0885fc | memcpy-compatible byte fallback | C | actual original byte copy, fixed minimal libc alternatives, config unknown |
| e08864a | memset-compatible byte fallback | C | byte fill in known work init |
| e06ff10 | K_MSEC-like timeout conversion | C | positive ordinary rate setting, ceil formula |
| e06d1a0 | K_SECONDS-like timeout conversion | C | positive ordinary preset, seconds→ticks |
| e0682a8 | unsigned 64-bit divide helper, exact runtime unknown | A | ordinary arithmetic and timeout caller, no compiler source identity |

Key correction of prior names: `e07db68(queue,dwork,ticks)` first argument queue, second delayable work object. See REPORT and evidence for explicit previous rate/save variable naming erratum. No mapped semaphore take/init caller, no unknown scheduling source assumption. Exact official public source references are linked in report.
