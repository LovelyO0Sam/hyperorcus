# 普通用户状态路径补充索引

| 名称 | 证据范围 [start,end) | 输入/输出 | 限制 |
|---|---|---|---|
| profile_select_auxiliary_tail | e0721c4..e0721da | 当前 profile 编号→独立 marker、flags、计数域重置 | 公共普通选择 tail，并非新完整函数；消费者未知 |
| dpi_table_inactive_return_gate | e070df4..e070dfa | 不活动 profile 分支在合法表写入后直接返回 | 物理 persistence 未测 |
| dpi_table_active_save_common_marker | e070e52..e070e6a | active 合法表才 save +共用 DPI auxiliary state | 未证 LED 或通知 |
| dpi_stage_save_flag | e070fc4..e070fd6 | stage 保存、普通附加 flag、DPI auxiliary state | 未知 flag 消费者 |
| rate_storage_cache_notify_tail | e070d24..e070d76 | 既有合法 rate store、缓存三 ordinal、save、延迟请求、auxiliary selector | 后继真实硬件/服务未执行 |
| rate_selector_alternate_path | e070d7a..e070dae | 已知 selector 的普通保存条件、缓存/marker 例外对照 | 真实连接语义未知 |
| ordinary_rate_enum_lookup | e06ffa8..e06ffc2 | 合法原厂 rate code→已有枚举 ordinal | 不是实时Hz |
| ordinary_rate_delayed_work_wrapper | e06ff90..e06ffa4 | 已证正常非零请求→正数 timeout conversion | 其他调用场景未测 |
| ordinary_rate_positive_timeout_conversion | e06ff10..e06ff3a | 正常 rate 请求5→157 ticks，已有 work/queue 请求边界 | scheduler/worker 未执行，真实 latency 未知 |

所有行普通原始 stock and W134 scoped CPU 指令回放或静态证据；原厂/W134相同。仅既有合法普通设置，有限 RAM fixture；不识别或运行任何未知硬件/特权路径。不指派 LED/颜色/通知意义。
