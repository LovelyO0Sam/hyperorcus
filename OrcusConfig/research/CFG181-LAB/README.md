# CFG181 — 配置器 1.81 AutoRecovery occupied 故障拒绝

W280–W292 sync BUSY 占用门控失效（W293 修复）。
自动恢复发生在唤醒/热插拔后，正是原厂配置写可能
在途的时机；DesiredConfig 新增 FaultOccupied
（schema 0x25b–0x267），ExecuteRestore 拒绝自动
恢复并提示升级 W293。手动 APPLY 不受影响（已有
全模式警告）。exe 本机无 csc 未编译；Windows 上
`build_driver.py --v181` 后跑 `test_r1_v181.ps1`。
