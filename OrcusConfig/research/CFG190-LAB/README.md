# CFG190 — 配置器 1.90 SensorArm 中央拒绝故障版

全部写表面普查（Diag true 写 + 5 个 arm
调用点）：手动 APPLY（CFG188）、AutoRecovery
（CFG187）、TryRestoreR1Preset（仅 schema
0x234）、RestoreR1Axis 重新 arm（CFG189）、
legacy 重试 arm（仅非 R1）均已拒绝或不可达
全模式死机/跳野故障版 W261/W273–W276；唯
SensorArm 本身无 schema 检查——未来调用点
漏检即死机/跳野，真实缺口（纵深防御）。
修复：SensorArm 在 Diag(10) 写前按
lastSchema 0x249/0x255–0x257 拒绝，
SensorStop 解除接管仍可用。补
test_r1_v190.ps1，build_driver 加 --v190。
驱动 exe 本机无 csc 未编译。固件不变
W293/池 33B/8B。
安全警告不变：**W273/W274/W276 不要刷**。
