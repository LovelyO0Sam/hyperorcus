# AUDIT433 — 混合游走扩大（纯测试）

AUDIT422 基础上同 HW 块 200×200 步加入：抬放
（队列样本 lift 位 0x08 混入 0x88/0x08/0x00/0xFF，
全 AUDIT356 队列模型，gate/probe 位随已提交 cfg
跟踪）、降档（period +8 且去 adaptive、mode
3→2→0）、计数饱和预置（merge HW+136/probe
HW+146 置 0xFFFE 回绕、barrier HW+145/跳过分桶
HW+148..151 置 254 饱和/无串扰）。温度漂移+迟到
注入+模式切换照旧，逐 op 精确。固件不变，池
33B/8B。安全警告不变：**W273/W274/W276 不要刷**。
