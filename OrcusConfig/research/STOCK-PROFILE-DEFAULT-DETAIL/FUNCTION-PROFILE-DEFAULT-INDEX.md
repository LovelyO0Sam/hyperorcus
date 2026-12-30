# 普通 Profile Default 补充证据索引

| 证据条目 | 范围 | 级别 | 所证 | 未知 |
|---|---|---|---|---|
| historical_ordinary_reset_template_prefix | e0721e4..e072202 | S/B | 历史用户普通 reset route 首个 template copy 调用、来源/普通目标/每profile stride | 不执行完整复制/reset，后续未知服务 |
| known_forward_copy | e0885fc..e088610 | S / prior N | 已有 W158 普通 byte-copy helper，静态确认前一分支指向该函数 | 本次不执行 reset copy |
| profile_template_known_fields | 三个已知profile source的8组已验证普通字段 | S | 800 DPI stage2、5档、1000Hz、LOD1.0 label、MS on、Sleep60、Rapid off、四个时序字段 | 未读取未知字段、真实 current/boot/reset/persistence |
| ordinary_DPI_apply_prefix | e0708e8..e07093a | N/B | 正常选档后800/800请求，轴 residual 清；覆盖仍可保持 | full apply/物理 CPI 未执行 |
| ordinary_delay_cache_copy | e06c108..e06c12e | N | explicit cache copy 新选档模板0/2/20/20 | 实际按键延迟/是否触发完整状态清理 |
| ordinary_curve_flag_getter / table provenance | e06899c..e0689c4 | S / prior N | 已知普通独立 per-profile curve table/cached flag 与首个 profile copy 范围独立 | curve 默认值、后续 reset 语义未知 |

S=静态；N=stock/W134 仅已知普通原始CPU虚拟回放；B=未执行的真实后续边界。前两行仅保留已知来源证据，不调用 historical reset 或未知服务。虚拟 ordinary default-field fixture 不等于真正 reset。
