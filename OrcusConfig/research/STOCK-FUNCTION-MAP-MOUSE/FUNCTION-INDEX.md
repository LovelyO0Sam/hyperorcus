# ORCUS ZERO 原厂普通 CPURAD 函数目录 (research aliases)

80 个已定位普通功能入口；地址为本地固定明文镜像的逻辑索引；并非完整函数体、原始符号或整个镜像反编译。下列 related 为已证相关路径/边界，不全是直接 BL；确切的23个已复核直接调用位于 functions.json。N=此前普通虚拟CPU回放，N+=本轮纯算术回放，S=静态，B=仅边界。检查跨度不是函数完整大小。


## timing

| 入口（推定名） | 地址 / 级别 | 输入 | 输出/作用 | 相关入口 | 证据 | 未知 |
|---|---|---|---|---|---|---|
| profile_apply | 0x0e0704d8 / N | selected profile ordinary rate/descriptor | apply ordinary transport-dependent rate and descriptor callback | rate_set, mode4_init, mode4_reapply | W149;W135 | other dynamic modes and sensor config callback internals |
| rate_set | 0x0e06de64 / N | known factory period request 1000/500/250/125 | ordinary compare and maintenance setting; 125 special115 | timer_irq | W149;W159 | no independent phase interface; other arguments not legal |
| timer_irq | 0x0e06dce8 / N | ordinary timer event | dispatch motion then maintenance/wheel; scheduler exit | motion_selector, maintenance, wheel_scan, irq_schedule_exit | W145;W149;W159 | actual physical timing and preemption |
| motion_selector | 0x0e072a7c / N | ordinary divider and mode descriptor | dispatch valid mode4 async launch; alternate fallback only if no callback | mode4_launch, source_publish, radio_dispatch_boundary | W145 | other modes/transition reachability; fallback not proven steady mode4 |
| maintenance | 0x0e0692dc / S | periodic ordinary state and accumulated counters | ordinary periodic accumulation/control calculation, possible deferred notification | ready_list_select | W159;W145 | precise feature/units/deferred consumer unknown |
| mode4_init | 0x0e0728c4 / N | mode4 selection and ordinary service results | install native descriptor and zero report divider/count | mode4_launch, motion_producer | W145;W146 | physical sensor configuration not executed |
| mode4_reapply | 0x0e072a20 / N | existing mode4 state | normal descriptor rebind/ordinary reapply | mode4_launch, motion_producer | W145;W146 | full physical apply not proven |

## spi

| 入口（推定名） | 地址 / 级别 | 输入 | 输出/作用 | 相关入口 | 证据 | 未知 |
|---|---|---|---|---|---|---|
| mode4_launch | 0x0e07efbc / N | ordinary ready/idle state and sensor status | one async motion read attempt or skip/recovery branch | spi_launch | W145;W146;W149 | hardware sensor status semantics and complete recovery internals |
| spi_launch | 0x0e06dc34 / N | ordinary read request and length, known ready state | accept/reject async transfer; no blocking wait | spi_completion_irq | W112;W134;W146 | actual SPI waveform and device ownership outside ordinary established path |
| spi_completion_irq | 0x0e06d7a0 / N | ordinary accepted SPI completion fixture | finish current transfer and call normal descriptor callback if enabled | motion_producer, irq_schedule_exit | W146;W134 | physical timing and late event order |
| spi_init | 0x0e06d820 / B | ordinary init request | ordinary SPI setup boundary | mode4_init | W146 | hardware configuration internals excluded |

## motion

| 入口（推定名） | 地址 / 级别 | 输入 | 输出/作用 | 相关入口 | 证据 | 未知 |
|---|---|---|---|---|---|---|
| motion_producer | 0x0e07eee0 / N | ordinary raw six-byte motion and nonzero length | stock decode to shared sample; notify worker; full queue policy | msgq_put, motion_worker | W113;W134;W145 | W134 changes payload ownership, exact physical arrival unknown |
| motion_worker | 0x0e07ef64 / N | queued notification and ordinary callback pointer | stock consumes notice and invokes shared sample; W134 consumes own record | msgq_get, motion_callback | W113;W134 | physical scheduling/timing and queue full policy unchanged |
| motion_context_init | 0x0e07f190 / N | ordinary configuration fixture | initialize native motion context/callback path | motion_producer, motion_worker | W134;W113 | all setup subpaths not decoded |
| motion_queue_init | 0x0e07f212 / N | ordinary queue init path | initialize motion notification or W134 payload queue | motion_worker | W134 | actual hardware lifecycle not measured |
| motion_thread_create | 0x0e07f244 / N | original initialization | create ordinary motion worker priority6 | motion_worker | W146 | actual context scheduling not measured |
| motion_callback | 0x0e072d64 / N | decoded motion status and signed X/Y | transform/accumulate and publish ordinary wired or wireless input | motion_flag, history_transform, axis_scale, source_publish, radio_dispatch_boundary, post_status_a, post_status_b | W134;W139;W146;W149;W158 | exact user-facing transform mode names and all auxiliary branches |
| motion_flag | 0x0e068c0c / S | no explicit input | ordinary byte gate for optional transform | history_transform | W134;W158 | meaning of gate/name not proven |
| history_transform | 0x0e069228 / S | profile index, signed X/Y, output pointers | pass/cumulate signed32 with clamp and additional helper | history_transform_boundary | W159;W134 | inner algorithm and feature name unknown |
| history_transform_boundary | 0x0e06886c / B | ordinary accumulated state/output pointers | opaque ordinary arithmetic helper boundary | — | map source static | not decoded; no assumptions |
| axis_scale | 0x0e072c60 / N+ | signed X/Y and two output pointers | optional per-axis ratio, signed residual carry, saturating signed16 | signed_divide64 | new pure arithmetic;W134 | actual setting origin/user-facing name unknown |
| signed_divide64 | 0x0e068208 / N+ | signed64 numerator and nonzero denominator | signed64 quotient toward zero and signed remainder | axis_scale | new pure arithmetic | only small positive-divisor normal samples replayed |
| post_status_a | 0x0e06a0a4 / B | ordinary end-of-motion status path | opaque post-status helper | — | W134;W158 | exact meaning not resolved |
| post_status_b | 0x0e06a0dc / B | alternate end-of-motion status path | opaque post-status helper | — | W134;W158 | exact meaning not resolved |
| radio_dispatch_boundary | 0x0e088808 / B | ordinary type8/wheel or type9/X/Y payload | ordinary result accepted/refused observed at boundary | — | W139;W158 | radio protocol/security/association internals excluded |
| transport_selector | 0x0e06ffc8 / S | ordinary current transport state | ordinary wired/wireless choice used by caller | motion_callback | W145;W158 | all returned values and state lifetime unknown |

## wheel

| 入口（推定名） | 地址 / 级别 | 输入 | 输出/作用 | 相关入口 | 证据 | 未知 |
|---|---|---|---|---|---|---|
| wheel_scan | 0x0e06c2c8 / N | ordinary encoder observations and profile | history transition recognition, optional gating, mapped ordinary event | button_wheel_map | W145;W159 | physical wheel timing and names of alternative modes unknown |
| button_wheel_map | 0x230027f0 / N | mapped ordinary button/wheel event and profile data | updates button state or queues ordinary wheel event; direct press may submit | wheel_worker, usb_submit, source_publish | W139;W154;W155 | other mapping actions not decoded |
| wheel_worker | 0x0e06b18c / N | ordinary wheel/button message | dispatch mapped ordinary event; wheel signed accumulation / ordinary wireless dispatch | msgq_get, radio_dispatch_boundary | W139;W145 | full mapping table and macros unknown |
| button_wheel_thread_create | 0x0e06c174 / N | normal initialization | create ordinary wheel/button worker priority2 | wheel_worker | W146 | physical switch debounce/edge producer beyond known input map |

## source

| 入口（推定名） | 地址 / 级别 | 输入 | 输出/作用 | 相关入口 | 证据 | 未知 |
|---|---|---|---|---|---|---|
| source_publish | 0x0e06df88 / N | ordinary type, payload pointer,length | allocate/copy source record; return accepted/refused | source_alloc, forward_copy, source_enqueue | W151;W158 | all legal source types/length contracts unknown |
| forward_copy | 0x0e0885fc / N | destination, source,length | forward bytewise copy exact original semantics | — | W158 | not general memmove contract |
| source_heap_init | 0x0e07d2e8 / N | normal initializer | native source heap initialized | source_alloc | W151 | unrelated allocators outside scope |
| source_alloc | 0x0e07ea68 / N | ordinary heap/size request | pointer or failure result | source_publish | W151 | general heap implementation not fully decoded |
| source_enqueue | 0x0e0857d0 / N | owned ordinary source node | append native FIFO / waiter wake boundary | source_get | W151 | normal scheduler switch not measured |
| source_get | 0x0e07d6ec / N | ordinary queue and wait choice | return owned node or block/wait | usb_consumer | W151;W153 | thread scheduling physical behavior unknown |
| source_peek | 0x0e0857fa / N | ordinary FIFO | borrow head without dequeue | source_get | W151 | not a reservation/owner guarantee |
| source_free | 0x0e085e8c / N | owned ordinary source allocation | release ordinary allocation | source_alloc | W151 | general allocator outside scope |

## usb

| 入口（推定名） | 地址 / 级别 | 输入 | 输出/作用 | 相关入口 | 证据 | 未知 |
|---|---|---|---|---|---|---|
| usb_ring_init | 0x0e08048a / N | ordinary ring initializer | initialize report ring | ring_push, ring_pop | W151 | actual hardware startup outside scope |
| usb_consumer | 0x23002cbc / N | owned source message | calls report conversion then frees source; attempts first pending | report_build, source_free, first_submit | W149;W151;W154 | uncertified independent retry |
| report_build | 0x23002a18 / N | ordinary source type2/3 and payload | materialize 8-byte report/queue; full tail merge policy or cached button state | ring_push | W149;W150;W155 | all auxiliary report types and saturation edge semantics outside scoped tests |
| ring_push | 0x0e06e9a8 / N | ordinary prepared report record | append ring if available, report admission | ring_pop, first_submit | W155;W149 | concurrent extra producer not proven safe |
| ring_pop | 0x23002e08 / N | ordinary ring state | consume current head on existing call | first_submit | W154;W155 | head owner identity not separately encoded in app completion |
| first_submit | 0x0e06e0d8 / N | ordinary BUSY/ring head | try pending submit if eligible; refusal retains head | usb_submit | W151;W152;W154 | no independent readiness guarantee after first failure |
| usb_submit | 0x0e06ea84 / N | ordinary report pointer,length | copy stable buffer and submit through normal class path | hid_submit | W154;W155 | exact physical host poll/transfer acceptance unknown |
| hid_submit | 0x0e082718 / N | ordinary class and payload | normal class submit boundary/descriptor preparation | desc_prepare | W153;W154 | physical controller service is external fixture |
| desc_prepare | 0x0e082684 / N | ordinary class and buffer | normal descriptor construction | descriptor_buffer_a, descriptor_buffer_b | W154 | general allocator and all auxiliary transfer types unknown |
| descriptor_buffer_a | 0x0e081384 / N | ordinary descriptor and buffer | records ordinary buffer pointer/length | descriptor_buffer_b | W154 | non-HID paths not decoded |
| descriptor_buffer_b | 0x0e08140c / N | ordinary descriptor and buffer | records ordinary software transfer fields | — | W154 | protected/other classes out of scope |
| class_metadata | 0x0e0823c6 / N | ordinary descriptor and class | ordinary class association | — | W154 | no proved origin/epoch cookie |
| ep_enqueue | 0x0e08326a / N | accepted normal descriptor | ordinary software endpoint enqueue | ep_dequeue | W153;W154 | no actual controller transfer or ready event proved |
| ep_dequeue | 0x0e08289e / N | ordinary endpoint state | remove accepted descriptor for external service | usb_event_post | W154 | actual device timing not measured |
| usb_event_post | 0x0e077294 / N | known ordinary type5/type6 software event | post SOF/completion event to driver worker | usb_driver_worker | W152;W154 | hardware IRQ delivery excluded |
| usb_driver_worker | 0x0e0772dc / N | ordinary raw software event | service known completion/SOF paths | in_complete_dispatch, sof_dispatch | W152;W153;W154 | other event types not reconstructed |
| in_complete_dispatch | 0x0e082000 / N | ordinary descriptor and result | dispatch class IN completion | class_complete | W154 | physical receipt/cancel order unknown |
| class_complete | 0x0e0824ec / N | ordinary class/descriptor/status | call app callback using known class/payload fields | app_complete_outer | W154 | exact terminal status semantics incomplete |
| app_complete_outer | 0x23004ea8 / N | ordinary HID class and buffer | application IN completion wrapper | app_complete | W154 | underlying physical transaction owner unknown |
| app_complete | 0x23002c5c / N | ordinary callback buffer and BUSY/ring state | original queue pop/next-submit logic | ring_pop, first_submit | W154 | direct versus queued owner mismatch demonstrated; no patch |
| sof_dispatch | 0x0e081a80 / N | ordinary SOF software message | configured class callback dispatch | class_sof_wrapper | W152 | physical SOF timestamp not measured |
| class_sof_wrapper | 0x0e0824a6 / N | ordinary class callback table | invoke known class SOF callback if present | mouse_sof_noop | W152 | other classes outside ordinary mouse scope |
| mouse_sof_noop | 0x0e080596 / N | ordinary SOF callback arguments | returns; no ordinary report retry | — | W152;W159 | not independent ready notification |
| usb_suspend | 0x0e06dee8 / N | ordinary suspend request | normal software lifecycle boundary | usb_resume | W151 | full physical cancellation not verified |
| usb_resume | 0x0e06defc / N | ordinary resume request | normal resume boundary | first_submit | W151 | whether stale descriptors complete later unknown |

## scheduler

| 入口（推定名） | 地址 / 级别 | 输入 | 输出/作用 | 相关入口 | 证据 | 未知 |
|---|---|---|---|---|---|---|
| msgq_put | 0x0e07d3e0 / N | normal RTOS fixed record/queue arg | put/wake or refusal boundary | ready_list_select | W134;W145 | all RTOS operations not decoded |
| msgq_get | 0x0e07d494 / N | known normal RTOS queue and timeout | dequeue/wait result | motion_worker, wheel_worker | W113;W134;W145 | scheduler context switch boundaries |
| ready_list_select | 0x0e07dcfc / N | ordinary ready/waiter state | choose candidate based on priority | irq_schedule_exit | W145 | no actual context switch measurement |
| irq_schedule_exit | 0x0e075398 / N | ordinary IRQ exit/current/ready state | request scheduling when candidate differs | — | W145 | system exception internals excluded |
| usb_driver_thread_create | 0x0e077470 / N | normal initialization | create driver worker priority -8 | usb_driver_worker | W153 | actual scheduling not measured |

## lifecycle

| 入口（推定名） | 地址 / 级别 | 输入 | 输出/作用 | 相关入口 | 证据 | 未知 |
|---|---|---|---|---|---|---|
| shutdown_register | 0x0e06d4dc / N | normal workqueue setup | register ordinary shutdown work priority5 | shutdown_entry | W146 | other system power services excluded |
| shutdown_handler_registration | 0x0e06d4b4 / N | ordinary work item setup | register native callback | shutdown_entry | W146 | actual trigger source not fully mapped |
| shutdown_entry | 0x0e06d538 / N | ordinary stop lifecycle | stop timer then SPI and clear normal descriptor/state | timer_stop, spi_stop, spi_teardown | W146 | whole power-down and real late completion order unknown |
| timer_stop | 0x0e06de10 / N | ordinary shutdown | disable normal timer pathway before descriptor clear | shutdown_entry | W145;W146 | hardware power behavior excluded |
| spi_stop | 0x0e06d984 / N | ordinary stop in progress | request stop; busy cleared in final teardown | spi_teardown | W146 | physical stop timing/endpoint cancel order unknown |
| spi_teardown | 0x0e06d9e4 / N | ordinary final shutdown | clear ordinary ready/busy state | mode4_reapply | W146 | actual late callback after new launch unknown |
| resume_thread_create | 0x0e06d23c / N | ordinary initialization | create resume worker priority10 | resume_worker_boundary | W146 | full platform resume not decoded |
| resume_worker_boundary | 0x0e06d298 / B | ordinary ready work | resume worker boundary only | mode4_reapply | W146 | platform transition and actually applied configuration unknown |

## settings

| 入口（推定名） | 地址 / 级别 | 输入 | 输出/作用 | 相关入口 | 证据 | 未知 |
|---|---|---|---|---|---|---|
| ordinary_control_thread_create | 0x0e070c0c / N | ordinary initialization | create normal control worker priority10 | ordinary_control_boundary | W146 | nonordinary control routes excluded |
| ordinary_control_boundary | 0x0e07249c / B | known ordinary profile work only | control worker boundary | profile_apply | W146 | unknown/other control protocol routes excluded |
| profile_select | 0x0e0721a0 / N | valid profile selection | update active index then request apply | profile_apply_defer | W146 | actual transform capture/apply generation unknown |
| profile_apply_defer | 0x0e070b80 / N | ordinary pending profile request | schedule deferred apply | profile_apply | W146 | hardware config and persistence not executed |
