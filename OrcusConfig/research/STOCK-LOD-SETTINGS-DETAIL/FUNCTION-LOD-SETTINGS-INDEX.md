# 普通功能补充索引

以下是既有普通 setter 分派中的内部 route 或已知函数的延伸范围，不是完整函数边界。N = 原厂/W134 scoped native CPU 复现（下层 callback/service fixture），B = 未执行的边界，S = 静态锚点。数字地址仅用于本地普通源级证据索引，不是设备操作步骤。

| 普通名称 | 证据范围 [start,end) | 级别 | 输入/输出及关系 | 未证 |
|---|---|---|---|---|
| angle_snap_set | e070ff0..e071032 | N | 合法 profile 与 bool→独立存储、选中后 driver callback、save | sensor 算法 |
| mode4_lod_set | e071106..e071186 | N | 五个合法 LOD 值→profile、选中 callback、普通辅助 marker、save | 物理 LOD/marker 消费者 |
| lod_read | e071186..e07119e | N | 指定 profile→同 stored LOD | 物理高度 |
| motion_sync_set | e07119e..e0711dc | N | 独立 bool→存储、选中 callback、save | 真实曝光/相位 |
| ripple_set | e071210..e07124e | N | 独立 bool→存储、选中 callback、save | sensor 内部滤波 |
| signed_angle_set | e071966..e0719b2 | N | 合法 signed angle→存储、save、选中 callback | 物理角度 |
| tracking_on_prefix | e0715f4..e071650 | N/B | bool on、普通 flag/marker 更新、分支到另外 mode service（止步） | active handler 完成、模式物理意义 |
| tracking_off_prefix | e071668..e0716a4 | N/B | bool off、普通 flag/marker 更新；rate-dependent dispatch 前止步 | active 全路径 |
| tracking_2k_inactive_return | e0716a4..e0716c2 | N | 已知 2K、inactive、Hyper off 普通分支至保存 | 其他 mode service |
| profile_feature_apply_prefix_extension | e07093a..e0709a6 | N/B | 既有 DPI apply 后顺序请求 Motion Sync、LOD、Ripple、angle、snap；测试终止 | 后续完整 apply |
| mode4_init_feature_extension | e07290a..e072992 | N | 普通初始化后同序五 callback 和 tail；opaque lower fixtures | 物理初始化 |

`e072a20` 已有普通 rebind wrapper 仅新增回放对照，不计作新函数。W135/W140 已知普通 UI 路径与 `STOCK-MOUSE-FUNCTION-DETAIL`、`STOCK-MOTION-QUALITY-DETAIL` 互补，不覆盖其他未知操作。
