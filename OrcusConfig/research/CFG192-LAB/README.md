# CFG192 — auto 选项严格解析（配置器 1.92）

LoadAutoState 扫描 auto-options.txt 时忽略
未知行、重复键后者胜，截断/篡改文件可静默
开启自动恢复与漂移自动应用。改为严格解析：
enabled/driftAuto 各恰好一次且 0/1，否则
两者全关并记录日志。驱动 exe 本机无 csc
无法编译（静态普查）。固件不变，W293。
**W273/W274/W276 不要刷**。
