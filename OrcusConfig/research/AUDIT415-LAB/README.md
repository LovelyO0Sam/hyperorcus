# AUDIT415 — 阶段汇总 4（AUDIT401–414）

14 个提交，固件保持 **W293**（schema 0x0268）、
配置器 **1.83**、池 **33B/8B**，无固件变更。

- 小桩群（block/clear/boot/pend418/kick/no-op）
  与 write_delta 解释器精确差分。
- 构建可复现性/HEX 校验、分配/分支目标普查、
  栈帧普查、字面量池普查。
- 采样解析/AutoRecovery 一致性（驱动 exe 本机
  无 csc 未编译）。
- 工具链：AUDIT408 post-index 偏移截断守卫
  （Keystone 静默取模），AUDIT409 历史重建
  21 代逐字节一致，AUDIT410 探针无新截断。
- 队列随机游走、cfg_set8 状态游走、文档/索引
  一致性、回归批跑 6/6。

安全警告不变：**W273/W274/W276 不要刷**。
未声称零 bug/实机效果；实机残余仍待数据
（曝光锁相、接收器转发空闲探针、点击排序、
暖复位 selector2、W293 loaded 采样）。
