# AUDIT399 — hw_sync_enter 精确差分（纯测试）

12000 组门状态×配置字×WR 失败注入×axis/legacy/
replay rc：occupied→0x16 无写；pending/busy/描述
符零→0x13 释放门；同步表 0x42 项 gate280 U 选择
（adaptive 种子 period&0x7f、gate-only 91、否则
表值 0x19）；首写失败→0x12；后续失败恢复 bank0
+replay→0x14、恢复失败→0x15；成功 BUSY 门保持
1、失败释放 0。调用序/rc/门精确。固件不变，
池 33B/8B。
