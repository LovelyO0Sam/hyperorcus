# CFG188 — 配置器 1.88 手动 APPLY 拒绝 arm 故障版

状态机/警告全分支普查发现真实缺口：AutoRecovery
已拒绝重新 arm W261（全模式死机）与
W273/W274/W276（合并分支跳野），但手动 APPLY
只有警告仍会 arm。修复：ApplyAll 在任何写入前
拒绝勾选接管时 arm schema 0x249/0x255–0x257，
取消勾选后仍可应用其他参数。补 CFG187 缺失的
Windows test_r1_v187.ps1 与 test_r1_v188.ps1，
build_driver 加 --v188。驱动 exe 本机无 csc
未编译。固件不变 W293/池 33B/8B。
安全警告不变：**W273/W274/W276 不要刷**。
