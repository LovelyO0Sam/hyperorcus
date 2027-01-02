# AUDIT405 — 采样解析/AutoRecovery 一致性（纯测试）

静态机检驱动显示数学与固件计数布局（AUDIT365）：
DeadlineSkips u16 位 16..31、BarrierDelta 饱和
字节位 8..15、EndError mod125 包裹 [-62,62]；
DeliverySummary 门（mode3、配置字稳定、秒数、
reads/decode/calls/wrap/reset 界）；AutoRecovery
常数（BackoffMs 长度=MaxAttempts 且递增、去抖<
漂移冷却<最大推迟）；DesiredConfig 捕获排除
schema 0x234、profile 1..5、adaptive 需 gate。
驱动 exe 本机无 csc 未编译。固件不变，池 33B/8B。
