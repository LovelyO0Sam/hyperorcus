# CFG189 — 配置器 1.89 恢复方向拒绝重新 arm 故障版

全部 arm 路径普查（手动/自动/预设/恢复）：
手动 APPLY（CFG188 写前拒绝）、AutoRecovery
（Fault261/FaultMerge 写前拒绝）、预设恢复
TryRestoreR1Preset（仅 schema 0x234）、预设
FillR1Preset（仅填 UI，APPLY 写入故 CFG188
覆盖）均已守卫；唯 RestoreR1Axis 已接管时
重新 arm 无故障拒绝——真实缺口。修复：
Mode==3 且 schema 0x249/0x255–0x257 时在
传感器复位前拒绝，设备不动；Mode==0 恢复
（不 arm）仍可用。另修正 test_r1_v187/v188
.ps1 加载名 1.187/1.188.exe（构建产物为
1.87/1.88.exe），补 test_r1_v189.ps1，
build_driver 加 --v189。驱动 exe 本机无 csc
未编译。固件不变 W293/池 33B/8B。
安全警告不变：**W273/W274/W276 不要刷**。
