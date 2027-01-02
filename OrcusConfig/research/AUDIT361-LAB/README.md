# AUDIT361 — 配置器文案/schema 一致性（纯测试）

机器核对驱动源码与故障表：6 个故障 schema 范围
（自适应 cbz/edge、合并跳野、INVSTATE、occupied、
分发、空闲探针）均有警告文案且 AutoRecovery 有对应
拒绝属性并被调用；R1Name 映射 0x240–0x268 连续
（仅 W275 跳号）；配置器 1.83/W293 标题一致。
固件不变。驱动 exe 本机未编译。
