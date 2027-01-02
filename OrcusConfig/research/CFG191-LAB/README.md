# CFG191 — 配置器 1.91 期望配置文件严格解析

DesiredConfig.Parse 此前接受截断/损坏的
desired-config.txt：缺失字段默认 0/false 且
能过 Validate，重复键 last-wins，自动恢复
可能写入无人捕获过的参数——真实缺口。
修复：Parse 要求 Serialize 的 16 个键各出现
恰一次、bool 字段仅 0/1、polling 为已知
回报率、非空畸形行拒绝。故障版拒绝与
SensorArm 中央拒绝不变。补 test_r1_v191.ps1，
build_driver 加 --v191。驱动 exe 本机无 csc
未编译。固件不变 W293/池 33B/8B。
安全警告不变：**W273/W274/W276 不要刷**。
