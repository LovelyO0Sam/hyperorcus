# 普通 Profile Save Request 补充索引

| 名称 | 已知普通证据范围 [start,end) | 等级 | 输入/输出 | 边界 |
|---|---|---|---|---|
| save_common_software_selector_prefix | e0737f4..e073808 | N/B | 合法普通 type8；selector1→既有 idle-refresh request | 未执行实际 refresh guard |
| type8_global_dirty_and_tail | e07381c..e07383a | N | 原始原子 dirty OR4，转入同一普通工作请求 | 不证明全 profile snapshot |
| type8_work_request_wrapper | e073588..e073598 | N/B | 同一普通 work/queue 18750 tick 请求 | 下层调度和 worker 未执行 |
| ordinary_inactive_DPI_return | e070df4..e070dfa | N | inactive table 更新后直接返回，无此 route save 请求 | 其他设置可能后继请求 |
| ordinary_active_DPI_save_call | e070e52..e070e5a | N | active table type8保存请求 | 实物持久化未知 |
| ordinary_stage_save_call | e070fc4..e070fcc | N | active/inactive合法stage type8请求 | 实物持久化未知 |
| ordinary_profile_change_save_call | e0721b6..e0721c4 | N | 活动profile真实软件 index 改变后保存/普通apply defer | 不是实际物理应用 |
| prior_shutdown_prefix (read-only control) | e06d538..e06d5e4 | S | 检查已知三个直接保存/调度 target；无匹配 | 其他函数及后段未检查，未执行shutdown |

N=stock/W134 已有普通 CPU虚拟回放；B=未知下层边界 fixture；S=静态控制对照。7个 scoped普通片段，主要新增保存请求语义；不将每个片段当成独立完整函数，不分析实际存储介质、未知工作回调或安全机制。
