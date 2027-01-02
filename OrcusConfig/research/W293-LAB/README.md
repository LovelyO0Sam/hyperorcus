# W293 — sync_enter occupied cbnz 截断修复（schema 0x0268，驱动 1.80）

AUDIT300 发现：W280 gate lead U 选择使 sync_enter
occupied 标签距 cbnz 138B（cbz/cbnz 前向范围 +126），
Keystone 静默截断偏移落入 not_ready 检查。W280–W292
arm 时若 SPI BUSY 被占用（原厂配置/profile 写在途），
占用门控被忽略：同步/legacy 表并发写入，失败路径还会
释放他人的 BUSY。W253–W279 距离 ≤126 不受影响。

修复：`cmp r0,#0; bne occupied`（sync_enter +2B）。
其余委托 recipe292。池 33B total / 8B max contiguous。
驱动 1.80 同步 schema 0x0268/W293，W280–W292 全模式
警告升级。exe 本机无 csc 未编译；Windows 上
`build_driver.py --v180` 后跑 `test_r1_v180.ps1`。
