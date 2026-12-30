# 普通 Battery Status 补充索引

| 名称 | 证据范围 [start,end) | 等级 | 输入 / 输出 | 未知 |
|---|---|---|---|---|
| ordinary_battery_read_route | e072180..e0721a0 | N/B | 普通已有 battery GET→opaque gate→缓存百分比0–100和另一个 byte→2 byte 普通回复 | gate 内部、电量换算、第一字节/充电、更新时机 |
| ordinary_reply_length | e072094..e072098 | N | 正常回复长度 | 不是单独新函数 |
| ordinary_invalid_status | e072086..e07208a / e0722c6..e0722ca | N | 拒绝状态 | 不是硬件电量/睡眠状态 |
| ordinary_return | e0721da..e0721dc | N | 返回原有 ordinary route | 公共退出，不计新功能 |

`N` 为 stock/W134 虚拟 CPU 普通原始指令回放。`B` 为实际 lower service 边界，本研究不执行或逆向。旧 `control-studio-v3` 普通 battery 检查源证据：只验证第二字节上限和长度，旧 mock固定[0,80]，无新物理语义。W140 当前普通面板无 battery/charge 组件；sleep setting 与实时状态不可混同。只新增 battery GET 普通内部 route，其余是既有公共回复/拒绝片段。
