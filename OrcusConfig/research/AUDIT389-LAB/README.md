# AUDIT389 — legacy_apply 精确差分（纯测试）

20000 组随机 legacy flags/high（含 cfg_set8 会拒的
畸形值）+ 第 k 次传感器写失败注入，逐次比对写序
与 rc：零值无写 rc1；ds 表/smooth 表/deadzone/
high-DPI bank13 滤波/restore bank7 顺序精确；首次
失败停并追加 bank0 恢复 (7f,0)、rc0。确认语义：
apply 不查 high 范围（load 查），畸形 high 照常
写 bank13。固件不变，池 33B/8B。
