"""Ordinary mouse CPURAD function index only; names are research aliases.
N = previous native ordinary CPU/virtual replay, with explicit external fixtures.
S = static statement supported by original instructions; no full native behavior claim.
B = ordinary call boundary/entry, internal semantic reconstruction incomplete.
Sizes are bounded comparison spans, NOT certified complete function lengths.
No protected/authentication/security/permission/boot/update or vendor private paths.
"""
ROWS='''
timing|profile_apply|0xe0704d8|0x220|N|W149;W135|selected profile ordinary rate/descriptor|apply ordinary transport-dependent rate and descriptor callback|rate_set;mode4_init;mode4_reapply|other dynamic modes and sensor config callback internals
timing|rate_set|0xe06de64|0x26|N|W149;W159|known factory period request 1000/500/250/125|ordinary compare and maintenance setting; 125 special115|timer_irq|no independent phase interface; other arguments not legal
timing|timer_irq|0xe06dce8|0x7e|N|W145;W149;W159|ordinary timer event|dispatch motion then maintenance/wheel; scheduler exit|motion_selector;maintenance;wheel_scan;irq_schedule_exit|actual physical timing and preemption
timing|motion_selector|0xe072a7c|0x1bc|N|W145|ordinary divider and mode descriptor|dispatch valid mode4 async launch; alternate fallback only if no callback|mode4_launch;source_publish;radio_dispatch_boundary|other modes/transition reachability; fallback not proven steady mode4
timing|maintenance|0xe0692dc|0xe6|S|W159;W145|periodic ordinary state and accumulated counters|ordinary periodic accumulation/control calculation, possible deferred notification|ready_list_select|precise feature/units/deferred consumer unknown
timing|mode4_init|0xe0728c4|0x12e|N|W145;W146|mode4 selection and ordinary service results|install native descriptor and zero report divider/count|mode4_launch;motion_producer|physical sensor configuration not executed
timing|mode4_reapply|0xe072a20|0x2c|N|W145;W146|existing mode4 state|normal descriptor rebind/ordinary reapply|mode4_launch;motion_producer|full physical apply not proven
spi|mode4_launch|0xe07efbc|0x98|N|W145;W146;W149|ordinary ready/idle state and sensor status|one async motion read attempt or skip/recovery branch|spi_launch|hardware sensor status semantics and complete recovery internals
spi|spi_launch|0xe06dc34|0x96|N|W112;W134;W146|ordinary read request and length, known ready state|accept/reject async transfer; no blocking wait|spi_completion_irq|actual SPI waveform and device ownership outside ordinary established path
spi|spi_completion_irq|0xe06d7a0|0x64|N|W146;W134|ordinary accepted SPI completion fixture|finish current transfer and call normal descriptor callback if enabled|motion_producer;irq_schedule_exit|physical timing and late event order
spi|spi_init|0xe06d820|0x20|B|W146|ordinary init request|ordinary SPI setup boundary|mode4_init|hardware configuration internals excluded
motion|motion_producer|0xe07eee0|0x66|N|W113;W134;W145|ordinary raw six-byte motion and nonzero length|stock decode to shared sample; notify worker; full queue policy|msgq_put;motion_worker|W134 changes payload ownership, exact physical arrival unknown
motion|motion_worker|0xe07ef64|0x24|N|W113;W134|queued notification and ordinary callback pointer|stock consumes notice and invokes shared sample; W134 consumes own record|msgq_get;motion_callback|physical scheduling/timing and queue full policy unchanged
motion|motion_context_init|0xe07f190|0x18|N|W134;W113|ordinary configuration fixture|initialize native motion context/callback path|motion_producer;motion_worker|all setup subpaths not decoded
motion|motion_queue_init|0xe07f212|0x08|N|W134|ordinary queue init path|initialize motion notification or W134 payload queue|motion_worker|actual hardware lifecycle not measured
motion|motion_thread_create|0xe07f244|0x18|N|W146|original initialization|create ordinary motion worker priority6|motion_worker|actual context scheduling not measured
motion|motion_callback|0xe072d64|0x24c|N|W134;W139;W146;W149;W158|decoded motion status and signed X/Y|transform/accumulate and publish ordinary wired or wireless input|motion_flag;history_transform;axis_scale;source_publish;radio_dispatch_boundary;post_status_a;post_status_b|exact user-facing transform mode names and all auxiliary branches
motion|motion_flag|0xe068c0c|0x06|S|W134;W158|no explicit input|ordinary byte gate for optional transform|history_transform|meaning of gate/name not proven
motion|history_transform|0xe069228|0xa2|S|W159;W134|profile index, signed X/Y, output pointers|pass/cumulate signed32 with clamp and additional helper|history_transform_boundary|inner algorithm and feature name unknown
motion|history_transform_boundary|0xe06886c|0x04|B|map source static|ordinary accumulated state/output pointers|opaque ordinary arithmetic helper boundary||not decoded; no assumptions
motion|axis_scale|0xe072c60|0xe2|N+|new pure arithmetic;W134|signed X/Y and two output pointers|optional per-axis ratio, signed residual carry, saturating signed16|signed_divide64|actual setting origin/user-facing name unknown
motion|signed_divide64|0xe068208|0x24|N+|new pure arithmetic|signed64 numerator and nonzero denominator|signed64 quotient toward zero and signed remainder|axis_scale|only small positive-divisor normal samples replayed
motion|post_status_a|0xe06a0a4|0x04|B|W134;W158|ordinary end-of-motion status path|opaque post-status helper||exact meaning not resolved
motion|post_status_b|0xe06a0dc|0x04|B|W134;W158|alternate end-of-motion status path|opaque post-status helper||exact meaning not resolved
motion|radio_dispatch_boundary|0xe088808|0x04|B|W139;W158|ordinary type8/wheel or type9/X/Y payload|ordinary result accepted/refused observed at boundary||radio protocol/security/association internals excluded
motion|transport_selector|0xe06ffc8|0x08|S|W145;W158|ordinary current transport state|ordinary wired/wireless choice used by caller|motion_callback|all returned values and state lifetime unknown
wheel|wheel_scan|0xe06c2c8|0x19c|N|W145;W159|ordinary encoder observations and profile|history transition recognition, optional gating, mapped ordinary event|button_wheel_map|physical wheel timing and names of alternative modes unknown
wheel|button_wheel_map|0x230027f0|0x18|N|W139;W154;W155|mapped ordinary button/wheel event and profile data|updates button state or queues ordinary wheel event; direct press may submit|wheel_worker;usb_submit;source_publish|other mapping actions not decoded
wheel|wheel_worker|0xe06b18c|0x32|N|W139;W145|ordinary wheel/button message|dispatch mapped ordinary event; wheel signed accumulation / ordinary wireless dispatch|msgq_get;radio_dispatch_boundary|full mapping table and macros unknown
wheel|button_wheel_thread_create|0xe06c174|0x14|N|W146|normal initialization|create ordinary wheel/button worker priority2|wheel_worker|physical switch debounce/edge producer beyond known input map
source|source_publish|0xe06df88|0x90|N|W151;W158|ordinary type, payload pointer,length|allocate/copy source record; return accepted/refused|source_alloc;forward_copy;source_enqueue|all legal source types/length contracts unknown
source|forward_copy|0xe0885fc|0x14|N|W158|destination, source,length|forward bytewise copy exact original semantics||not general memmove contract
source|source_heap_init|0xe07d2e8|0x10|N|W151|normal initializer|native source heap initialized|source_alloc|unrelated allocators outside scope
source|source_alloc|0xe07ea68|0x10|N|W151|ordinary heap/size request|pointer or failure result|source_publish|general heap implementation not fully decoded
source|source_enqueue|0xe0857d0|0x10|N|W151|owned ordinary source node|append native FIFO / waiter wake boundary|source_get|normal scheduler switch not measured
source|source_get|0xe07d6ec|0x10|N|W151;W153|ordinary queue and wait choice|return owned node or block/wait|usb_consumer|thread scheduling physical behavior unknown
source|source_peek|0xe0857fa|0x08|N|W151|ordinary FIFO|borrow head without dequeue|source_get|not a reservation/owner guarantee
source|source_free|0xe085e8c|0x12|N|W151|owned ordinary source allocation|release ordinary allocation|source_alloc|general allocator outside scope
usb|usb_ring_init|0xe08048a|0x10|N|W151|ordinary ring initializer|initialize report ring|ring_push;ring_pop|actual hardware startup outside scope
usb|usb_consumer|0x23002cbc|0x3a|N|W149;W151;W154|owned source message|calls report conversion then frees source; attempts first pending|report_build;source_free;first_submit|uncertified independent retry
usb|report_build|0x23002a18|0x18|N|W149;W150;W155|ordinary source type2/3 and payload|materialize 8-byte report/queue; full tail merge policy or cached button state|ring_push|all auxiliary report types and saturation edge semantics outside scoped tests
usb|ring_push|0xe06e9a8|0x18|N|W155;W149|ordinary prepared report record|append ring if available, report admission|ring_pop;first_submit|concurrent extra producer not proven safe
usb|ring_pop|0x23002e08|0x08|N|W154;W155|ordinary ring state|consume current head on existing call|first_submit|head owner identity not separately encoded in app completion
usb|first_submit|0xe06e0d8|0x18|N|W151;W152;W154|ordinary BUSY/ring head|try pending submit if eligible; refusal retains head|usb_submit|no independent readiness guarantee after first failure
usb|usb_submit|0xe06ea84|0x18|N|W154;W155|ordinary report pointer,length|copy stable buffer and submit through normal class path|hid_submit|exact physical host poll/transfer acceptance unknown
usb|hid_submit|0xe082718|0x10|N|W153;W154|ordinary class and payload|normal class submit boundary/descriptor preparation|desc_prepare|physical controller service is external fixture
usb|desc_prepare|0xe082684|0x10|N|W154|ordinary class and buffer|normal descriptor construction|descriptor_buffer_a;descriptor_buffer_b|general allocator and all auxiliary transfer types unknown
usb|descriptor_buffer_a|0xe081384|0x08|N|W154|ordinary descriptor and buffer|records ordinary buffer pointer/length|descriptor_buffer_b|non-HID paths not decoded
usb|descriptor_buffer_b|0xe08140c|0x08|N|W154|ordinary descriptor and buffer|records ordinary software transfer fields||protected/other classes out of scope
usb|class_metadata|0xe0823c6|0x08|N|W154|ordinary descriptor and class|ordinary class association||no proved origin/epoch cookie
usb|ep_enqueue|0xe08326a|0x10|N|W153;W154|accepted normal descriptor|ordinary software endpoint enqueue|ep_dequeue|no actual controller transfer or ready event proved
usb|ep_dequeue|0xe08289e|0x10|N|W154|ordinary endpoint state|remove accepted descriptor for external service|usb_event_post|actual device timing not measured
usb|usb_event_post|0xe077294|0x18|N|W152;W154|known ordinary type5/type6 software event|post SOF/completion event to driver worker|usb_driver_worker|hardware IRQ delivery excluded
usb|usb_driver_worker|0xe0772dc|0x20|N|W152;W153;W154|ordinary raw software event|service known completion/SOF paths|in_complete_dispatch;sof_dispatch|other event types not reconstructed
usb|in_complete_dispatch|0xe082000|0x10|N|W154|ordinary descriptor and result|dispatch class IN completion|class_complete|physical receipt/cancel order unknown
usb|class_complete|0xe0824ec|0x10|N|W154|ordinary class/descriptor/status|call app callback using known class/payload fields|app_complete_outer|exact terminal status semantics incomplete
usb|app_complete_outer|0x23004ea8|0x08|N|W154|ordinary HID class and buffer|application IN completion wrapper|app_complete|underlying physical transaction owner unknown
usb|app_complete|0x23002c5c|0x24|N|W154|ordinary callback buffer and BUSY/ring state|original queue pop/next-submit logic|ring_pop;first_submit|direct versus queued owner mismatch demonstrated; no patch
usb|sof_dispatch|0xe081a80|0x10|N|W152|ordinary SOF software message|configured class callback dispatch|class_sof_wrapper|physical SOF timestamp not measured
usb|class_sof_wrapper|0xe0824a6|0x0e|N|W152|ordinary class callback table|invoke known class SOF callback if present|mouse_sof_noop|other classes outside ordinary mouse scope
usb|mouse_sof_noop|0xe080596|0x02|N|W152;W159|ordinary SOF callback arguments|returns; no ordinary report retry||not independent ready notification
usb|usb_suspend|0xe06dee8|0x10|N|W151|ordinary suspend request|normal software lifecycle boundary|usb_resume|full physical cancellation not verified
usb|usb_resume|0xe06defc|0x10|N|W151|ordinary resume request|normal resume boundary|first_submit|whether stale descriptors complete later unknown
scheduler|msgq_put|0xe07d3e0|0x18|N|W134;W145|normal RTOS fixed record/queue arg|put/wake or refusal boundary|ready_list_select|all RTOS operations not decoded
scheduler|msgq_get|0xe07d494|0x18|N|W113;W134;W145|known normal RTOS queue and timeout|dequeue/wait result|motion_worker;wheel_worker|scheduler context switch boundaries
scheduler|ready_list_select|0xe07dcfc|0x18|N|W145|ordinary ready/waiter state|choose candidate based on priority|irq_schedule_exit|no actual context switch measurement
scheduler|irq_schedule_exit|0xe075398|0x18|N|W145|ordinary IRQ exit/current/ready state|request scheduling when candidate differs||system exception internals excluded
scheduler|usb_driver_thread_create|0xe077470|0x10|N|W153|normal initialization|create driver worker priority -8|usb_driver_worker|actual scheduling not measured
lifecycle|shutdown_register|0xe06d4dc|0x2a|N|W146|normal workqueue setup|register ordinary shutdown work priority5|shutdown_entry|other system power services excluded
lifecycle|shutdown_handler_registration|0xe06d4b4|0x10|N|W146|ordinary work item setup|register native callback|shutdown_entry|actual trigger source not fully mapped
lifecycle|shutdown_entry|0xe06d538|0x110|N|W146|ordinary stop lifecycle|stop timer then SPI and clear normal descriptor/state|timer_stop;spi_stop;spi_teardown|whole power-down and real late completion order unknown
lifecycle|timer_stop|0xe06de10|0x46|N|W145;W146|ordinary shutdown|disable normal timer pathway before descriptor clear|shutdown_entry|hardware power behavior excluded
lifecycle|spi_stop|0xe06d984|0x50|N|W146|ordinary stop in progress|request stop; busy cleared in final teardown|spi_teardown|physical stop timing/endpoint cancel order unknown
lifecycle|spi_teardown|0xe06d9e4|0x84|N|W146|ordinary final shutdown|clear ordinary ready/busy state|mode4_reapply|actual late callback after new launch unknown
lifecycle|resume_thread_create|0xe06d23c|0x42|N|W146|ordinary initialization|create resume worker priority10|resume_worker_boundary|full platform resume not decoded
lifecycle|resume_worker_boundary|0xe06d298|0x08|B|W146|ordinary ready work|resume worker boundary only|mode4_reapply|platform transition and actually applied configuration unknown
settings|ordinary_control_thread_create|0xe070c0c|0x44|N|W146|ordinary initialization|create normal control worker priority10|ordinary_control_boundary|nonordinary control routes excluded
settings|ordinary_control_boundary|0xe07249c|0x08|B|W146|known ordinary profile work only|control worker boundary|profile_apply|unknown/other control protocol routes excluded
settings|profile_select|0xe0721a0|0x3a|N|W146|valid profile selection|update active index then request apply|profile_apply_defer|actual transform capture/apply generation unknown
settings|profile_apply_defer|0xe070b80|0x34|N|W146|ordinary pending profile request|schedule deferred apply|profile_apply|hardware config and persistence not executed
'''

def entries():
 for line in ROWS.strip().splitlines():
  group,name,address,span,grade,evidence,inp,out,related,unknown=line.split('|')
  yield dict(group=group,name=name,address=int(address,16),span=int(span,16),grade=grade,evidence=evidence,
             inputs=inp,outputs=out,related=related.split(';')if related else [],unknown=unknown)

