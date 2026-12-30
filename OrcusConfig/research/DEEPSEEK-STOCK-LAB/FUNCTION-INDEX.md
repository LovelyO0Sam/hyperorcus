# 236 个入口根的恢复索引

地址是镜像虚拟地址；复制到 SRAM 的入口同时保留来源地址于 JSON。`跨度` 为本次恢复的 `footprint_end - start`，包含可达指令、PC 相对字面量和已解析跳转表；不等于原厂符号长度。

## 鼠标 CPURAD（176 项）

| 入口 | 别名 | V5 类型 | 恢复跨度 | 指令 | 表 | 相对 V5 | 共享 |
|---|---|---|---:|---:|---:|---|---|
| `0xe068208` | signed_divide64 | bounded_entry_or_block | 160 B | 50 | 0 | 扩展到 CFG 闭合 | - |
| `0xe0682a8` | ordinary_unsigned_divide_helper | bounded_entry_or_block | 50 B | 17 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06875c` | periodic_speed_estimator | bounded_entry_or_block | 272 B | 93 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06886c` | optional_gain_transform | bounded_entry_or_block | 208 B | 76 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06893c` | effective_DPI_resolver | bounded_entry_or_block | 96 B | 32 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06899c` | known_ordinary_curve_profile_flag_getter | bounded_entry_or_block | 44 B | 15 | 0 | 扩展到 CFG 闭合 | - |
| `0xe0689c8` | ordinary_DPI_preparation | bounded_entry_or_block | 148 B | 57 | 0 | 扩展到 CFG 闭合 | - |
| `0xe068c0c` | motion_flag | bounded_entry_or_block | 12 B | 3 | 0 | 扩展到 CFG 闭合 | - |
| `0xe068c18` | ordinary_DPI_apply | bounded_entry_or_block | 128 B | 40 | 0 | 扩展到 CFG 闭合 | - |
| `0xe068c98` | temporary_DPI_override_set | bounded_entry_or_block | 32 B | 8 | 0 | 扩展到 CFG 闭合 | - |
| `0xe068cb8` | temporary_DPI_override_clear | bounded_entry_or_block | 16 B | 4 | 0 | 扩展到 CFG 闭合 | - |
| `0xe069228` | history_transform | bounded_entry_or_block | 180 B | 55 | 0 | 扩展到 CFG 闭合 | - |
| `0xe0692dc` | ordinary_inactive_maintenance | bounded_entry_or_block | 276 B | 86 | 0 | 扩展到 CFG 闭合 | - |
| `0xe069ca4` | ordinary_button_work_init_0 | bounded_entry_or_block | 16 B | 3 | 0 | 原跨度已等价 | - |
| `0xe069cb4` | ordinary_button_work_init_1 | bounded_entry_or_block | 16 B | 3 | 0 | 原跨度已等价 | - |
| `0xe069cc4` | ordinary_button_work_init_2 | bounded_entry_or_block | 16 B | 3 | 0 | 原跨度已等价 | - |
| `0xe069cd4` | ordinary_button_work_init_3 | bounded_entry_or_block | 16 B | 3 | 0 | 原跨度已等价 | - |
| `0xe069ce4` | ordinary_button_work_init_4 | bounded_entry_or_block | 16 B | 3 | 0 | 原跨度已等价 | - |
| `0xe069d78` | ordinary_button_work_init_5 | bounded_entry_or_block | 16 B | 3 | 0 | 原跨度已等价 | - |
| `0xe069d88` | ordinary_button_work_init_6 | bounded_entry_or_block | 16 B | 3 | 0 | 原跨度已等价 | - |
| `0xe069e88` | ordinary_button_work_init_7 | bounded_entry_or_block | 16 B | 3 | 0 | 原跨度已等价 | - |
| `0xe06a0a4` | post_status_a | external_boundary | 56 B | 17 | 0 | 边界体静态扩展 | - |
| `0xe06a0dc` | post_status_b | external_boundary | 40 B | 12 | 0 | 边界体静态扩展 | - |
| `0xe06a104` | ordinary_button_alternate_wrapper_0 | external_boundary | 288 B | 102 | 1 | 边界体静态扩展 | - |
| `0xe06a224` | ordinary_button_alternate_wrapper_1 | external_boundary | 308 B | 108 | 1 | 边界体静态扩展 | - |
| `0xe06a358` | ordinary_button_continuation_wrapper_2 | bounded_entry_or_block | 80 B | 30 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06a3a8` | ordinary_button_continuation_wrapper_3 | bounded_entry_or_block | 80 B | 30 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06a3f8` | ordinary_button_continuation_wrapper_4 | bounded_entry_or_block | 88 B | 34 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06a450` | ordinary_button_continuation_wrapper_5 | bounded_entry_or_block | 88 B | 34 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06a4a8` | ordinary_button_continuation_wrapper_6 | bounded_entry_or_block | 88 B | 34 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06a500` | ordinary_button_continuation_wrapper_7 | bounded_entry_or_block | 88 B | 34 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06ab28` | ordinary_button_workqueue_setup | bounded_entry_or_block | 80 B | 22 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06abe8` | ordinary_button_stop_cleanup_prefix | bounded_entry_or_block | 240 B | 73 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06ad60` | ordinary_button_start_init_prefix | bounded_entry_or_block | 596 B | 182 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06b18c` | wheel_worker | bounded_entry_or_block | 3068 B | 1083 | 4 | 扩展到 CFG 闭合 | - |
| `0xe06c108` | known_ordinary_delay_cache_copy | bounded_entry_or_block | 48 B | 18 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06c138` | ordinary_pre_press_delay_get | bounded_entry_or_block | 12 B | 3 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06c150` | ordinary_pre_release_delay_get | bounded_entry_or_block | 12 B | 3 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06c15c` | ordinary_post_press_delay_get | bounded_entry_or_block | 12 B | 3 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06c168` | ordinary_post_release_delay_get | bounded_entry_or_block | 12 B | 3 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06c174` | button_wheel_thread_create | bounded_entry_or_block | 100 B | 28 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06c2c8` | ordinary_wheel_scan_complete | bounded_entry_or_block | 460 B | 176 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06d1a0` | ordinary_idle_timeout_conversion | bounded_entry_or_block | 56 B | 16 | 0 | 原跨度已等价 | - |
| `0xe06d23c` | resume_thread_create | bounded_entry_or_block | 80 B | 23 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06d28c` | ordinary_resume_self_suspend_wrapper | bounded_entry_or_block | 12 B | 2 | 0 | 原跨度已等价 | - |
| `0xe06d298` | resume_worker_boundary | external_boundary | 528 B | 167 | 0 | 边界体静态扩展 | - |
| `0xe06d4a8` | ordinary_resume_request_wrapper | bounded_entry_or_block | 12 B | 2 | 0 | 原跨度已等价 | - |
| `0xe06d4b4` | ordinary_sleep_work_init | bounded_entry_or_block | 16 B | 3 | 0 | 原跨度已等价 | - |
| `0xe06d4c4` | ordinary_sleep_schedule_dispatch | bounded_entry_or_block | 24 B | 7 | 0 | 原跨度已等价 | - |
| `0xe06d4dc` | shutdown_register | bounded_entry_or_block | 52 B | 15 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06d538` | known_ordinary_shutdown_static_control | bounded_entry_or_block | 320 B | 97 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06d678` | ordinary_sleep_refresh_software_guard | bounded_entry_or_block | 92 B | 28 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06d6d4` | ordinary_single_request_guarded_helper | bounded_entry_or_block | 36 B | 11 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06d6f8` | ordinary_1unit_request_existing_boundary | external_boundary | 60 B | 17 | 0 | 边界体静态扩展 | - |
| `0xe06d7a0` | spi_completion_irq | bounded_entry_or_block | 128 B | 40 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06d820` | spi_init | external_boundary | 356 B | 118 | 0 | 边界体静态扩展 | - |
| `0xe06d984` | spi_stop | bounded_entry_or_block | 96 B | 31 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06d9e4` | spi_teardown | bounded_entry_or_block | 152 B | 51 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06dc34` | spi_launch | bounded_entry_or_block | 180 B | 56 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06dce8` | timer_irq | bounded_entry_or_block | 148 B | 52 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06de10` | timer_stop | bounded_entry_or_block | 84 B | 23 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06de64` | rate_set | bounded_entry_or_block | 48 B | 16 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06dee8` | Suspend ordinary USB input owner | bounded_entry_or_block | 20 B | 5 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06defc` | Resume ordinary USB input owner | bounded_entry_or_block | 24 B | 6 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06df14` | Ordinary source gate / software time mark | bounded_entry_or_block | 52 B | 14 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06df48` | ordinary_lifecycle_clear_source_gate_and_mark | bounded_entry_or_block | 32 B | 9 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06df88` | source_publish | bounded_entry_or_block | 172 B | 59 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06e034` | ordinary_aux_IN_completion_direct_target_boundary | external_boundary | 164 B | 64 | 0 | 边界体静态扩展 | - |
| `0xe06e0d8` | first_submit | bounded_entry_or_block | 56 B | 19 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06e9a8` | ring_push | bounded_entry_or_block | 148 B | 52 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06ea84` | usb_submit | bounded_entry_or_block | 100 B | 34 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06ff10` | ordinary_rate_timeout_conversion | bounded_entry_or_block | 48 B | 14 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06ff90` | ordinary_rate_delayed_work_wrapper | bounded_entry_or_block | 24 B | 7 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06ffa8` | ordinary_rate_enum_lookup | bounded_entry_or_block | 32 B | 12 | 0 | 扩展到 CFG 闭合 | - |
| `0xe06ffc8` | ordinary_transport_selector_getter | bounded_entry_or_block | 12 B | 3 | 0 | 扩展到 CFG 闭合 | - |
| `0xe0704d8` | profile_apply | bounded_entry_or_block | 544 B | 208 | 0 | 原跨度已等价 | - |
| `0xe0708e8` | known_DPI_apply_prefix | bounded_entry_or_block | 276 B | 91 | 0 | 扩展到 CFG 闭合 | - |
| `0xe070b80` | profile_apply_defer | bounded_entry_or_block | 56 B | 18 | 0 | 扩展到 CFG 闭合 | - |
| `0xe070c0c` | ordinary_control_thread_create | bounded_entry_or_block | 88 B | 25 | 0 | 扩展到 CFG 闭合 | - |
| `0xe070c70` | Group-1 ordinary configuration subset only | localized_entry_without_span | 3512 B | 1265 | 2 | 新增完整跨度 | - |
| `0xe071fe8` | Group-0 ordinary configuration subset only | localized_entry_without_span | 1204 B | 384 | 2 | 新增完整跨度 | - |
| `0xe0721a0` | profile_select | bounded_entry_or_block | 268 B | 28 | 0 | 扩展到 CFG 闭合 | - |
| `0xe07249c` | ordinary_control_boundary | external_boundary | 236 B | 83 | 1 | 边界体静态扩展 | - |
| `0xe0728c4` | ordinary_mode_initializer_selection_prefix | bounded_entry_or_block | 236 B | 85 | 0 | 原跨度已等价 | - |
| `0xe072a20` | ordinary_rebind_selection_prefix | bounded_entry_or_block | 68 B | 21 | 0 | 扩展到 CFG 闭合 | - |
| `0xe072a7c` | ordinary_report_selector_descriptor_gate | bounded_entry_or_block | 484 B | 175 | 0 | 扩展到 CFG 闭合 | - |
| `0xe072c60` | axis_scale | bounded_entry_or_block | 260 B | 79 | 0 | 扩展到 CFG 闭合 | - |
| `0xe072d64` | existing normal callback aggregate counters and motion-valid gate | bounded_entry_or_block | 856 B | 289 | 0 | 扩展到 CFG 闭合 | - |
| `0xe0730bc` | ordinary_axis_coefficient_cap_selection | bounded_entry_or_block | 236 B | 84 | 0 | 扩展到 CFG 闭合 | - |
| `0xe0731a8` | ordinary_mouse_class_ready_record_lookup | bounded_entry_or_block | 48 B | 20 | 0 | 扩展到 CFG 闭合 | - |
| `0xe0733ac` | ordinary_application_lifecycle_consumer | bounded_entry_or_block | 296 B | 107 | 2 | 扩展到 CFG 闭合 | - |
| `0xe0734d4` | Normal recovery wrapper | bounded_entry_or_block | 40 B | 13 | 0 | 扩展到 CFG 闭合 | - |
| `0xe073588` | known_type8_work_request_wrapper | bounded_entry_or_block | 20 B | 5 | 0 | 扩展到 CFG 闭合 | - |
| `0xe0737f4` | known_save_common_software_selector_prefix | bounded_entry_or_block | 124 B | 40 | 0 | 扩展到 CFG 闭合 | - |
| `0xe075398` | irq_schedule_exit | bounded_entry_or_block | 32 B | 10 | 0 | 扩展到 CFG 闭合 | - |
| `0xe075f94` | Ordinary driver free boundary | bounded_entry_or_block | 56 B | 23 | 0 | 扩展到 CFG 闭合 | - |
| `0xe077294` | usbd_event_carrier (role only) | bounded_entry_or_block | 72 B | 26 | 0 | 原跨度已等价 | - |
| `0xe0772dc` | usbd_thread (role only) | bounded_entry_or_block | 404 B | 135 | 1 | 扩展到 CFG 闭合 | - |
| `0xe077470` | usbd_pre_init | bounded_entry_or_block | 148 B | 44 | 0 | 扩展到 CFG 闭合 | - |
| `0xe077504` | usbd_device_init_core (role only) | bounded_entry_or_block | 48 B | 17 | 0 | 扩展到 CFG 闭合 | - |
| `0xe07835c` | Scoped SOF software event origin | bounded_entry_or_block | 1824 B | 625 | 0 | 扩展到 CFG 闭合 | - |
| `0xe07d2e8` | source_heap_init | bounded_entry_or_block | 36 B | 12 | 0 | 扩展到 CFG 闭合 | - |
| `0xe07d3e0` | msgq_put | bounded_entry_or_block | 180 B | 67 | 0 | 扩展到 CFG 闭合 | - |
| `0xe07d494` | msgq_get | bounded_entry_or_block | 200 B | 78 | 0 | 扩展到 CFG 闭合 | - |
| `0xe07d55c` | ordinary_USB_mutex_lock | bounded_entry_or_block | 240 B | 88 | 0 | 原跨度已等价 | - |
| `0xe07d64c` | ordinary_USB_mutex_unlock | bounded_entry_or_block | 160 B | 58 | 0 | 扩展到 CFG 闭合 | - |
| `0xe07d6ec` | source_queue_get | bounded_entry_or_block | 100 B | 37 | 0 | 扩展到 CFG 闭合 | - |
| `0xe07d750` | ordinary_SPI_completion_sem_give | bounded_entry_or_block | 104 B | 35 | 0 | 扩展到 CFG 闭合 | - |
| `0xe07db68` | ordinary_delayable_work_reschedule | bounded_entry_or_block | 92 B | 32 | 0 | 扩展到 CFG 闭合 | - |
| `0xe07dcfc` | ready_list_select | bounded_entry_or_block | 132 B | 56 | 0 | 扩展到 CFG 闭合 | - |
| `0xe07de80` | ordinary_thread_self_suspend_marker_prefix | bounded_entry_or_block | 240 B | 87 | 0 | 扩展到 CFG 闭合 | - |
| `0xe07e0bc` | ordinary_thread_resume_marker_prefix | bounded_entry_or_block | 60 B | 18 | 0 | 扩展到 CFG 闭合 | - |
| `0xe07e670` | ordinary_kernel_timeout_insert_prefix | bounded_entry_or_block | 292 B | 94 | 0 | 扩展到 CFG 闭合 | - |
| `0xe07ea68` | source_alloc | bounded_entry_or_block | 20 B | 5 | 0 | 扩展到 CFG 闭合 | - |
| `0xe07eee0` | existing normal producer guard and shared side-byte store | bounded_entry_or_block | 132 B | 45 | 0 | 扩展到 CFG 闭合 | - |
| `0xe07ef64` | motion_worker | bounded_entry_or_block | 48 B | 15 | 0 | 扩展到 CFG 闭合 | - |
| `0xe07efbc` | ordinary_mode4_launch_prefix | bounded_entry_or_block | 188 B | 63 | 0 | 扩展到 CFG 闭合 | - |
| `0xe07f190` | motion_context_init | bounded_entry_or_block | 384 B | 106 | 0 | 扩展到 CFG 闭合 | 含 0xe07f212,0xe07f244 |
| `0xe07f212` | motion_queue_init | bounded_entry_or_block | 254 B | 55 | 0 | 扩展到 CFG 闭合 | 含 0xe07f244 |
| `0xe07f244` | motion_thread_create | bounded_entry_or_block | 204 B | 37 | 0 | 扩展到 CFG 闭合 | 位于 0xe07f190,0xe07f212 |
| `0xe08006a` | curve_interpolate | bounded_entry_or_block | 480 B | 165 | 0 | 原跨度已等价 | - |
| `0xe0802e6` | ordinary_button_state_atomic_get | bounded_entry_or_block | 6 B | 2 | 0 | 原跨度已等价 | - |
| `0xe080306` | ordinary_button_state_atomic_set | bounded_entry_or_block | 14 B | 5 | 0 | 原跨度已等价 | - |
| `0xe08047c` | ordinary_source_gate_atomic_store | bounded_entry_or_block | 14 B | 5 | 0 | 原跨度已等价 | - |
| `0xe08048a` | Original report ring initialization/reset | bounded_entry_or_block | 18 B | 8 | 0 | 原跨度已等价 | - |
| `0xe08053c` | ordinary_registered_iface_ready_callback | bounded_entry_or_block | 30 B | 11 | 0 | 原跨度已等价 | - |
| `0xe080596` | ordinary_mouse_class_sof_callback | complete_trivial_return | 2 B | 1 | 0 | 原跨度已等价 | - |
| `0xe08059a` | ordinary_aux_IN_completion_veneer | bounded_entry_or_block | 4 B | 1 | 0 | 原跨度已等价 | - |
| `0xe081384` | descriptor_buffer_a | bounded_entry_or_block | 38 B | 16 | 0 | 扩展到 CFG 闭合 | - |
| `0xe08140c` | descriptor_buffer_b | bounded_entry_or_block | 12 B | 6 | 0 | 扩展到 CFG 闭合 | - |
| `0xe0816f2` | usbd_is_suspended | complete_trivial_getter | 10 B | 3 | 0 | 原跨度已等价 | - |
| `0xe081a80` | usbd_class_bcast_event | bounded_entry_or_block | 68 B | 32 | 0 | 原跨度已等价 | - |
| `0xe082000` | usbd_class_handle_xfer | bounded_entry_or_block | 18 B | 7 | 0 | 原跨度已等价 | - |
| `0xe082086` | usbd_register_class | localized_entry_without_span | 144 B | 53 | 0 | 新增完整跨度 | - |
| `0xe0823c6` | usbd_ep_enqueue | bounded_entry_or_block | 48 B | 18 | 0 | 扩展到 CFG 闭合 | - |
| `0xe0824a6` | usbd_hid_sof | bounded_entry_or_block | 14 B | 7 | 0 | 原跨度已等价 | - |
| `0xe0824b4` | usbd_hid_suspended | complete_trivial_return | 2 B | 1 | 0 | 原跨度已等价 | - |
| `0xe0824b6` | usbd_hid_get_desc | bounded_entry_or_block | 16 B | 7 | 0 | 原跨度已等价 | - |
| `0xe0824ec` | usbd_hid_request | bounded_entry_or_block | 150 B | 54 | 0 | 原跨度已等价 | - |
| `0xe082582` | usbd_hid_disable | bounded_entry_or_block | 34 B | 14 | 0 | 原跨度已等价 | - |
| `0xe0825a4` | usbd_hid_enable | bounded_entry_or_block | 64 B | 23 | 0 | 扩展到 CFG 闭合 | - |
| `0xe0825e6` | usbd_hid_resumed | complete_trivial_return | 2 B | 1 | 0 | 原跨度已等价 | - |
| `0xe082684` | hid_dev_submit_report | bounded_entry_or_block | 148 B | 52 | 0 | 原跨度已等价 | - |
| `0xe082718` | hid_submit | bounded_entry_or_block | 6 B | 3 | 0 | 原跨度已等价 | - |
| `0xe08271e` | hid_dev_register | localized_entry_without_span | 12 B | 6 | 0 | 新增完整跨度 | - |
| `0xe08289e` | Software endpoint dequeue at simulated completion | bounded_entry_or_block | 8 B | 3 | 0 | 原跨度已等价 | - |
| `0xe082a30` | Register normal interrupt endpoint | localized_entry_without_span | 82 B | 31 | 0 | 新增完整跨度 | - |
| `0xe082bac` | udc_ep_enqueue | bounded_entry_or_block | 80 B | 35 | 0 | 原跨度已等价 | - |
| `0xe082c8a` | udc_enable | localized_entry_without_span | 82 B | 33 | 0 | 新增完整跨度 | - |
| `0xe082d1c` | udc_init | bounded_entry_or_block | 94 B | 34 | 0 | 扩展到 CFG 闭合 | - |
| `0xe083034` | ordinary_USB_registered_lock_callback | bounded_entry_or_block | 28 B | 9 | 0 | 原跨度已等价 | - |
| `0xe083162` | ordinary_USB_registered_unlock_callback | bounded_entry_or_block | 18 B | 6 | 0 | 原跨度已等价 | - |
| `0xe08326a` | Low-level software enqueue | bounded_entry_or_block | 64 B | 24 | 0 | 原跨度已等价 | - |
| `0xe0832aa` | Initialize software controller state | localized_entry_without_span | 550 B | 184 | 0 | 新增完整跨度 | - |
| `0xe0855fc` | msgq_init | bounded_entry_or_block | 30 B | 10 | 0 | 原跨度已等价 | - |
| `0xe08561a` | msgq_purge | bounded_entry_or_block | 134 B | 50 | 0 | 原跨度已等价 | - |
| `0xe0857d0` | source_queue_append | bounded_entry_or_block | 22 B | 9 | 0 | 原跨度已等价 | - |
| `0xe0857fa` | source_queue_peek | bounded_entry_or_block | 8 B | 3 | 0 | 原跨度已等价 | - |
| `0xe085830` | ordinary_unschedule_helper | bounded_entry_or_block | 30 B | 11 | 0 | 原跨度已等价 | - |
| `0xe08585c` | ordinary_queued_work_cancel_prefix | bounded_entry_or_block | 102 B | 40 | 0 | 扩展到 CFG 闭合 | - |
| `0xe08599e` | ordinary_delayable_work_init | bounded_entry_or_block | 24 B | 10 | 0 | 原跨度已等价 | - |
| `0xe0859ba` | ordinary_async_delayable_cancel | bounded_entry_or_block | 38 B | 12 | 0 | 原跨度已等价 | - |
| `0xe085c28` | ordinary_timeout_unlink_no_link_boundary | bounded_entry_or_block | 80 B | 27 | 0 | 扩展到 CFG 闭合 | - |
| `0xe085e8c` | source_free | bounded_entry_or_block | 14 B | 5 | 0 | 原跨度已等价 | - |
| `0xe0885fc` | ordinary_forward_byte_copy | bounded_entry_or_block | 26 B | 11 | 0 | 原跨度已等价 | - |
| `0xe08864a` | ordinary_byte_fill | bounded_entry_or_block | 16 B | 7 | 0 | 原跨度已等价 | - |
| `0xe088808` | radio_dispatch_boundary | external_boundary | 8 B | 1 | 0 | 边界体静态扩展 | - |
| `0x23001c60` | button_continuation_schedule | bounded_entry_or_block | 448 B | 151 | 0 | 扩展到 CFG 闭合 | - |
| `0x23001e20` | button_edge_state | bounded_entry_or_block | 448 B | 170 | 0 | 扩展到 CFG 闭合 | - |
| `0x23001fe0` | button_continuation_state | bounded_entry_or_block | 416 B | 159 | 0 | 扩展到 CFG 闭合 | - |
| `0x230027f0` | ordinary_wheel_map_queue_prefix | bounded_entry_or_block | 476 B | 165 | 0 | 扩展到 CFG 闭合 | - |
| `0x23002a18` | report_build | bounded_entry_or_block | 580 B | 197 | 1 | 扩展到 CFG 闭合 | - |
| `0x23002c5c` | Ordinary mouse application completion (copied code) | bounded_entry_or_block | 96 B | 36 | 0 | 扩展到 CFG 闭合 | - |
| `0x23002cbc` | usb_consumer | bounded_entry_or_block | 96 B | 34 | 1 | 扩展到 CFG 闭合 | - |
| `0x23002e08` | ring_pop | bounded_entry_or_block | 84 B | 32 | 0 | 扩展到 CFG 闭合 | - |
| `0x23004ea8` | Original mouse class callback veneer (copied code) | bounded_entry_or_block | 4 B | 1 | 0 | 原跨度已等价 | - |

## 接收器 CPURAD（60 项）

| 入口 | 别名 | V5 类型 | 恢复跨度 | 指令 | 表 | 相对 V5 | 共享 |
|---|---|---|---:|---:|---:|---|---|
| `0xe0b267c` | ordinary_gate_set | localized_entry_without_span | 64 B | 18 | 0 | 新增完整跨度 | - |
| `0xe0b26bc` | ordinary_gate_clear | localized_entry_without_span | 40 B | 12 | 0 | 新增完整跨度 | - |
| `0xe0b26f4` | ordinary gated coalesced notification | localized_entry_without_span | 24 B | 8 | 0 | 新增完整跨度 | - |
| `0xe0b270c` | ordinary gated coalesced notification | localized_entry_without_span | 44 B | 14 | 0 | 新增完整跨度 | - |
| `0xe0b27f8` | ordinary_worker_start | localized_entry_without_span | 156 B | 42 | 0 | 新增完整跨度 | - |
| `0xe0b2a94` | followup_consumer_prefix | localized_entry_without_span | 68 B | 17 | 0 | 新增完整跨度 | - |
| `0xe0b2b28` | ring_init | localized_entry_without_span | 28 B | 9 | 0 | 新增完整跨度 | - |
| `0xe0b2b78` | rate_divisor_existing | localized_entry_without_span | 80 B | 32 | 1 | 新增完整跨度 | - |
| `0xe0b351c` | class_lookup | localized_entry_without_span | 48 B | 20 | 0 | 新增完整跨度 | - |
| `0xe0b35a8` | sof_wrapper | localized_entry_without_span | 92 B | 31 | 0 | 新增完整跨度 | - |
| `0xe0b3604` | ordinary_life_app | localized_entry_without_span | 376 B | 141 | 1 | 新增完整跨度 | - |
| `0xe0b3794` | class_init_register | localized_entry_without_span | 376 B | 126 | 0 | 新增完整跨度 | - |
| `0xe0b5e40` | descriptor_reject_free | external_boundary | 56 B | 23 | 0 | 边界体静态扩展 | - |
| `0xe0b6efc` | ordinary_life_consumer | localized_entry_without_span | 144 B | 49 | 0 | 新增完整跨度 | - |
| `0xe0b6f8c` | ordinary_life_queue | localized_entry_without_span | 112 B | 38 | 0 | 新增完整跨度 | - |
| `0xe0bb370` | followup_post_boundary | external_boundary | 180 B | 67 | 0 | 边界体静态扩展 | - |
| `0xe0bb67c` | generic FIFO get | localized_entry_without_span | 100 B | 37 | 0 | 新增完整跨度 | - |
| `0xe0bbaf8` | generic post boundary | external_boundary | 92 B | 32 | 0 | 边界体静态扩展 | - |
| `0xe0bbf00` | generic scheduler wait boundary | external_boundary | 68 B | 22 | 0 | 边界体静态扩展 | - |
| `0xe0bcf52` | clear_busy | localized_entry_without_span | 16 B | 6 | 0 | 新增完整跨度 | - |
| `0xe0bcf8a` | reset_six_rings | localized_entry_without_span | 18 B | 8 | 0 | 新增完整跨度 | - |
| `0xe0bcf9c` | assign_busy | localized_entry_without_span | 14 B | 5 | 0 | 新增完整跨度 | - |
| `0xe0bcfe6` | readiness | localized_entry_without_span | 30 B | 11 | 0 | 新增完整跨度 | - |
| `0xe0bd040` | app_complete_veneer | localized_entry_without_span | 4 B | 1 | 0 | 新增完整跨度 | - |
| `0xe0bdaf0` | mixed_dispatch_boundary | external_boundary | 50 B | 22 | 0 | 边界体静态扩展 | - |
| `0xe0be668` | descriptor_allocate | external_boundary | 38 B | 16 | 0 | 边界体静态扩展 | - |
| `0xe0be918` | stack_enable_boundary | external_boundary | 92 B | 33 | 0 | 边界体静态扩展 | - |
| `0xe0be974` | stack_disable_boundary | external_boundary | 60 B | 21 | 0 | 边界体静态扩展 | - |
| `0xe0bf584` | driver_enqueue | external_boundary | 48 B | 18 | 0 | 边界体静态扩展 | - |
| `0xe0bf5b4` | complete_free | external_boundary | 6 B | 2 | 0 | 边界体静态扩展 | - |
| `0xe0bf61c` | ordinary_life_registration | localized_entry_without_span | 44 B | 17 | 0 | 新增完整跨度 | - |
| `0xe0bf648` | ordinary_life_publisher | localized_entry_without_span | 28 B | 11 | 0 | 新增完整跨度 | - |
| `0xe0bf6aa` | generic_in_complete | localized_entry_without_span | 150 B | 54 | 0 | 新增完整跨度 | - |
| `0xe0bf740` | class_disable | localized_entry_without_span | 34 B | 14 | 0 | 新增完整跨度 | - |
| `0xe0bf762` | class_enable | localized_entry_without_span | 64 B | 23 | 0 | 新增完整跨度 | - |
| `0xe0bf7a6` | register_native | localized_entry_without_span | 72 B | 30 | 0 | 新增完整跨度 | - |
| `0xe0bf842` | class_submit | localized_entry_without_span | 148 B | 52 | 0 | 新增完整跨度 | - |
| `0xe0bf8d6` | submit_dispatch | localized_entry_without_span | 6 B | 3 | 0 | 新增完整跨度 | - |
| `0xe0bf8dc` | register_dispatch | localized_entry_without_span | 12 B | 6 | 0 | 新增完整跨度 | - |
| `0xe0c1f18` | generic lower release boundary | external_boundary | 56 B | 17 | 0 | 边界体静态扩展 | - |
| `0xe0c205c` | generic FIFO append/internal put | localized_entry_without_span | 208 B | 78 | 0 | 新增完整跨度 | - |
| `0xe0c212c` | generic unwrap returned source | localized_entry_without_span | 24 B | 11 | 0 | 新增完整跨度 | - |
| `0xe0c2144` | generic FIFO init | localized_entry_without_span | 16 B | 5 | 0 | 新增完整跨度 | - |
| `0xe0c2154` | generic FIFO append/internal put | localized_entry_without_span | 22 B | 9 | 0 | 新增完整跨度 | - |
| `0xe0c27ba` | generic provenance-preserving allocation shim | localized_entry_without_span | 48 B | 17 | 0 | 新增完整跨度 | - |
| `0xe0c27ea` | ordinary source release shim | localized_entry_without_span | 14 B | 5 | 0 | 新增完整跨度 | - |
| `0x23001838` | complete_ring | localized_entry_without_span | 132 B | 46 | 0 | 新增完整跨度 | - |
| `0x230018bc` | adapter | localized_entry_without_span | 256 B | 90 | 1 | 新增完整跨度 | - |
| `0x230019bc` | normal source consumer entry | localized_entry_without_span | 516 B | 184 | 1 | 新增完整跨度 | 含 0x23001a0c |
| `0x23001a0c` | first_ring_service | localized_entry_without_span | 436 B | 102 | 0 | 新增完整跨度 | 位于 0x230019bc |
| `0x23001bc0` | ring_push | localized_entry_without_span | 144 B | 52 | 0 | 新增完整跨度 | - |
| `0x23001c50` | ring_peek | localized_entry_without_span | 72 B | 28 | 0 | 新增完整跨度 | - |
| `0x23001c98` | ring_pop | localized_entry_without_span | 60 B | 26 | 0 | 新增完整跨度 | - |
| `0x23001cd4` | rate_mode_existing | localized_entry_without_span | 14 B | 6 | 0 | 新增完整跨度 | - |
| `0x23001ce2` | alternate_push | localized_entry_without_span | 122 B | 41 | 0 | 新增完整跨度 | - |
| `0x23001d5c` | alternate_service | localized_entry_without_span | 320 B | 101 | 0 | 新增完整跨度 | - |
| `0x23001e9c` | submit | localized_entry_without_span | 104 B | 41 | 0 | 新增完整跨度 | - |
| `0x230029ac` | normal_rate_apply | localized_entry_without_span | 480 B | 190 | 1 | 新增完整跨度 | - |
| `0x23003960` | generic FIFO get | localized_entry_without_span | 8 B | 1 | 0 | 新增完整跨度 | - |
| `0x23003970` | ordinary source release shim | localized_entry_without_span | 8 B | 1 | 0 | 新增完整跨度 | - |

