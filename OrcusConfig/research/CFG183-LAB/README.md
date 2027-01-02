# CFG183 — 配置器 1.83 W273/W274/W276 合并跳野警告

AUDIT353 复核发现：W273/W274/W276（schema
0x255–0x257）生产者深度≥2 合并分支 `bhs.w #merge`
误编码跳野、全模式受影响（W277 已修），但驱动 1.82
只在 W276–W279 自适应说明里警告，W273/W274 看起来
健康，AutoRecovery 在门控/连续模式还会对三代自动
恢复重刷配置。

1.83：全模式警告条加入该故障；AutoRecovery 新增
FaultMerge 全模式拒绝自动恢复。exe 本机无 csc
未编译；Windows 上 `build_driver.py --v183` 后跑
`test_r1_v183.ps1`。固件不变（W293）。
